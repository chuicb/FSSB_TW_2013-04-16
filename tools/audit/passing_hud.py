"""Tie the three local commands to UI 5, its roster lookup, and the named cast effect."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import witnesses
from lobby_ui import panel, screen
from opening_hud import BASE, FULL
from opening_probe import string
from passing_probe import document, hx, indexed, literal

TABLES = {
    'passing-ui': 'cmd sendVA first second bytes at257zero handler dispatchVA at257set',
    'passing-timeoff': 'path slot name members rect',
    'passing-name': 'incoming oldLength keyHit remove append final340 finalName',
    'passing-cast': 'state cmd tag team K x y key literal call list path source texture width height',
}
COMMANDS = (
    (3, 0x516E18, '-1', '', 0x686283, 0x69D270, 0x68628F),
    (10, 0x4D6728, 'P+32', 'P+0', 0x68635F, 0x6A23A0, 0x68636B),
    (10, 0x4809E7, '-1', '', 0x68635F, 0x6A23A0, 0x68636B),
    (11, 0x52D771, 'P+32', '2', 0x686375, 0x6A28C0, 0x686381),
)


def transfer(team, old_length, hit):
    remove = old_length > 1
    write = team != -1
    name = ('R+1' if hit else '空') if write else ('空' if remove else '沿用')
    return int(remove), int(write), team if write or remove else None, name


def position(k, team):
    return ((714 if team else 312), 90) if k == 2 else ((877 if team else 155), 28)


def verify(c):
    instructions(
        c,
        {
            0x516DD1: 'mov dword ptr [ebp - 0x2038], 0xffffffff',
            0x516E18: 'push 3',
            0x516E6A: 'mov dword ptr [0x1188620], 0x18',
            0x516E76: 'mov dword ptr [0x1188620], 0x14',
            0x4D66C7: 'push 4',
            0x4D66D7: 'call 0xfe0cc4',
            0x4D66EE: 'push 4',
            0x4D66FB: 'call 0xfe0cc4',
            0x4D6728: 'push 0xa',
            0x4D6732: 'mov eax, dword ptr [edx + 0xa0]',
            0x4808FB: 'push 5',
            0x480943: 'push 0x3c',
            0x480982: 'push 0x34',
            0x4809A6: 'mov dword ptr [ebp - 4], 0xffffffff',
            0x4809AD: 'push 4',
            0x4809BA: 'call 0xfe0cc4',
            0x4809E7: 'push 0xa',
            0x4809F1: 'mov edx, dword ptr [eax + 0xa0]',
            0x52D4DB: 'sub eax, 7',
            0x52D4E4: 'cmp dword ptr [ebp - 0x2028], 0xe',
            0x52D4F7: 'movzx edx, byte ptr [ecx + 0x52d7ac]',
            0x52D4FE: 'jmp dword ptr [edx*4 + 0x52d794]',
            0x52D640: 'push 0',
            0x52D642: 'push 3',
            0x52D644: 'push 6',
            0x52D64C: 'call 0x49b2a0',
            0x52D65D: 'cmp dword ptr [ecx + 0x20], 0',
            0x52D679: 'call 0x49b2a0',
            0x52D696: 'call 0x49b2a0',
            0x52D69B: 'mov dword ptr [ebp - 0x200c], 2',
            0x52D71D: 'call 0xfe0cc4',
            0x52D744: 'call 0xfe0cc4',
            0x52D771: 'push 0xb',
            0x52D77B: 'mov eax, dword ptr [edx + 0xa0]',
            0x52D781: 'call eax',
            0x685F3C: 'movzx ecx, byte ptr [eax + 0x101]',
            0x685F45: 'je 0x68619c',
            0x68628F: 'call 0x69d270',
            0x68636B: 'call 0x6a23a0',
            0x686381: 'call 0x6a28c0',
            0x68B7A6: 'push 0x108f8bc',
            0x68B7BC: 'mov dword ptr [edx + 0x164], eax',
            0x69D2A0: 'mov dword ptr [ecx + 0x168], edx',
            0x69D2AB: 'fstp dword ptr [eax + 0x16c]',
            0x69D2B1: 'cmp dword ptr [ebp - 8], -1',
            0x69D2BC: 'mov edx, dword ptr [ecx + 0x164]',
            0x69D2D0: 'call eax',
            0x69D2D4: 'cmp dword ptr [ebp - 8], 0xa',
            0x69D2DA: 'cmp dword ptr [ebp - 8], 0',
            0x69D2F9: 'call eax',
            0x69D308: 'call 0xc407f0',
            0x6A23C3: 'cmp dword ptr [eax + 0x90], 0',
            0x6A23F6: 'cmp dword ptr [ebp - 8], -1',
            0x6A2442: 'call 0x5a8a30',
            0x6A2470: 'call 0x5a8a30',
            0x6A2506: 'fld dword ptr [0x107ef3c]',
            0x6A2520: 'mov eax, dword ptr [edx + 0x148]',
            0x6A2632: 'mov dword ptr [edx + 0x154], 0xffffffff',
            0x6A264D: 'call 0x4459c0',
            0x6A269D: 'call 0x6ac0b0',
            0x6A26A2: 'cmp dword ptr [ebp - 8], -1',
            0x6A26CF: 'fld dword ptr [0x107ef3c]',
            0x6A283E: 'mov dword ptr [eax + 0x154], ecx',
            0x6A2854: 'call 0x4459c0',
            0x6A28A4: 'call 0x6ac0b0',
            0x5A8A43: 'mov ecx, dword ptr [eax + 0x118c]',
            0x5A8A79: 'mov edx, dword ptr [ecx + 0x118c]',
            0x5A8AA7: 'mov eax, dword ptr [edx + 0x1c]',
            0x5A8AB2: 'add eax, 8',
            0x6A2930: 'movzx edx, byte ptr [ecx + 0x101]',
            0x6A2939: 'je 0x6a2969',
            0x6A2994: 'mov edx, dword ptr [ecx + 0x1298]',
            0x6A29A0: 'cmp dword ptr [ebp - 0xa8], 2',
            0x6A29A9: 'cmp dword ptr [ebp - 0x20], 0',
            0x6A29AD: 'jne 0x6a29da',
            0x6A2A68: 'cmp dword ptr [ebp - 0xe0], 3',
            0x6A2A7B: 'jmp dword ptr [ecx*4 + 0x6a2d38]',
            0x6A2C22: 'push 0x1090c34',
            0x6A2C6D: 'call 0x58bc10',
        },
    )
    screen(c, 5, 'Game', {40: 0x685F30, 41: 0x6894B0})
    require(indexed(c, 0x52D794, 0, 0x52D7AC) == 0x52D640 and indexed(c, 0x6A2D38, 2) == 0x6A2BC2, 'cast paths')
    require(
        [literal(c, v)[3] for v in (0x6A29AF, 0x6A29DA, 0x6A29B8, 0x6A2A0B, 0x6A2A36, 0x6A2A14)]
        == [312, 714, 90, 155, 877, 28],
        'cast placement',
    )
    witnesses(
        c,
        {
            228809: '-1',
            228812: '3, &v67',
            201983: 'Src[8]',
            201986: '(*(_DWORD *)v10 + 160))(v10, 10, v8, v9 - (_BYTE *)v8);',
            163745: '-1',
            163747: '10, &v7',
            238591: 'case 7:',
            238597: 'Src = 2',
            238640: '11, v7',
            416726: '-1',
            416731: 'C407F0',
            419047: '144)',
            419051: '*a2',
            419062: '5A8A30',
            419063: 'v6 + 1',
            419070: '- 1',
            419092: '0x14u',
            419097: '-1',
            419119: '340)',
            419120: '328',
            419121: '6AC0B0',
            419294: 'case 2',
            419306: 'cast_steal',
            419311: '58BC10',
            301707: 'i[7]',
            301708: 'i + 2',
        },
    )


def report(c, sc, record, check):
    verify(c)
    for cmd, send, first, second, entry, handler, pc in COMMANDS:
        other = indexed(c, 0x686840, cmd, 0x68689C)
        require(indexed(c, 0x6868F0, cmd) == entry and other == 0x686197, hx(pc))
        instructions(c, {pc: f'call {handler:#x}', send: f'push {cmd if cmd < 10 else hex(cmd)}'})
        record(
            'passing-ui',
            cmd,
            hx(send),
            first,
            second,
            8 if second else 4,
            hx(entry),
            hx(handler),
            hx(pc),
            hx(other),
        )
    widget = string(c, 0x68B7A6)
    for path in (BASE, FULL, 'ui_game/ui_game1.bml'):
        control = panel(sc, path)[widget]
        require(control.tag == 'spritevartexture' and len(control.sources) == 20, 'timeoff control')
        record('passing-timeoff', path, control.index, widget, len(control.sources), control.targets[0][1])
    for team, old, hit in product((-1, 0, 1), (0, 1, 2, 5), (0, 1)):
        record('passing-name', team, old, hit, *transfer(team, old, hit))
    key = string(c, 0x6A2C22)
    ((index, path),) = [(i, p) for i, (name, p) in enumerate(sc.effects) if name == key]
    src = path[:-3] + 'bml'
    (tex,) = [d for a, b, d in sc.refs if (a, b) == (src, 'effect.texture')]
    require(
        sc.refs['effect/effectlist.bml', 'effect.file', path] == 1 and {src, tex} <= sc.entries, 'effect lookup'
    )
    rows = []
    for k, team in product(range(3), (0, 1)):
        coords = position(k, team)
        record(
            'passing-cast',
            7,
            11,
            2,
            team,
            k,
            *coords,
            key,
            '6A2C22',
            '6A2C6D',
            index,
            path,
            src,
            tex,
            *sc.images[tex],
        )
        rows.append(row(k, team, *coords))
    document(
        'hud',
        '從換鍵到畫面：隱藏數字、更新名字與 cast_steal',
        [
            [
                '## UI5 的 3、10、11',
                '',
                '限對應的 G.v40 為 `685F30`，且 G+257=0。另一張跳表這三碼都到 `686197`。編號是本機命令，不是[場上訊息號](passing-relay.md)。',
                '',
                '1. [接者 N=0](passing-receiver.md) 的一例 `516E18` 給命令 3 一個 −1。`69D270` 抄值到 G+360、清 +364，−1 呼 +356.v9(0)，而 0…9 會開並選圖。`68B7A6` 取 `s_vartexture_timeoff`，一般和全場 BML 的序號分別是 3、4，都有 20 個來源。不能把 −1 當成畫 0 或自此重設比賽鐘。',
                '2. `4D6650` 給命令 10 兩個 dword（隊、鍵）。`6A23A0` 在 G+144 非零時，第一欄不為 −1 才讀第二欄。`5A8A30` 從 I+4492 名單按節點 +28，即 R+20 查，命中取 **R+1** 的名字。未命中以空字串繼續，不用球員鍵當名字。',
                '3. `6A23A0` 除了換 G+328 名字與 +340 隊別還有 `6AC0B0`。舊 +332 非零且減一後仍非零才做舊項；首值非 −1 才做新項。`480730` 在有系統指標且 F=0 的分支也給 UI5 命令 10，卻只有一個 −1，**不會跟第二欄**。`passing-name.tsv` 的 oldLength 直接代入 +332，不是中文字符個數。',
            ],
            [
                '## 特效不等於抄截統計',
                '',
                '[PassIn](passing-events.md) 的 `51A103` 或 `51A135` 另呼 `52D4A0`。若當前狀態為 7，命令 11 用隊欄和 2。`6A28C0` 第 2 格取 `cast_steal` 交 `58BC10`。下列為給定版型／隊別的兩座標，z=0。',
                *table('K', 'P+32', 'x', 'y'),
                *rows,
                '',
                f'包內 `effect/effectlist.bml` 第 {index} 項（從 0 起）以 `{path}` 為值，對應 `{src}` 及 `{tex}`。這只能證明特效鍵及相容資源，不能以此判定該玩家已獲一筆抄截或特效真的播出。',
            ],
        ],
        check,
    )
