"""Game resource load: separate the current-player selectors and the per-row R→P copies."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, document, slot

TABLES = {
    'opening-roster': 'input R field sourceVA P C size how destinationVA line',
    'opening-identities': 'allow11B687C replay11B69A8 flag6744 Q lookup lookupVA firstKey otherKey writes104 writes140 last104 last140',
    'opening-objects': 'P site initVA usingVA line use',
}
# The player key and team are read from 6030; 6017's presentation slot is a different field.
COPIES = (
    (6030, 20, '球員鍵', 0xA129AA, 0, None, 4, '579380 第二參數', 0x579419, 277721),
    (6017, 24, 'iCharacterType', 0xA129B1, 36, None, 4, '57B400 查值', 0x579421, 277722),
    (None, 1, '名字', 0xA12AD5, 8, None, None, '4459C0', 0xA12AE2, 816832),
    (None, 1, '名字', 0xA12AEA, 20, None, None, '4459C0', 0xA12AF7, 816833),
    (6030, 16, '隊', 0xA12B05, 32, None, 4, '直接', 0xA12B08, 816834),
    (6017, 28, 'iFace', 0xA12B14, 4, None, 4, '直接', 0xA12B17, 816835),
    (6030, 52, '14 欄', 0xA12B53, 52, None, 56, '4×14', 0xA12B57, 816837),
    (6017, 688, 'iPosition', 0xA12B66, 668, None, 4, '直接', 0xA12B6C, 816838),
    (6030, 744, '旗組一', 0xA12BBE, 672, None, 64, '5B9410 參數', 0xA12BE1, 816852),
    (6030, 808, '旗組二', 0xA12BED, 736, None, 84, '5B9410 參數', 0xA12C10, 816858),
    (None, 108, '區塊', 0xA12C1D, 108, None, 560, 'memcpy', 0xA12C2B, 816859),
    (6030, 712, '單 byte', 0xA12CAD, 40, 2344, 4, '零擴展', 0xA12CBD, 816866),
    (6030, 713, '單 byte', 0xA12CC6, 40, 2348, 4, '零擴展', 0xA12CD6, 816867),
    (None, 1000, '地址', 0xA12AC0, 964, None, 4, '加位移，非取值', 0xA12ACC, 816831),
)


def identity(allow, replay, flag, q, local, first):
    """Two populated lookups, unchanged Q. Symbolic writes to manager +104/+140 (not P+104)."""
    head = (allow or replay) and (flag or q == 2)
    pc = 0xA11E0A if head else (0xA11DC0 if allow or replay else 0xA11E36)
    a, b = (-1, first) if head else (local, None)
    writes = [a]
    other = [a]
    if allow:
        other.append(a)
    if replay and q == 2:
        writes.append(b)
        other.extend([b, b])
    return '首筆' if head else '名字', f'{pc:X}', a, b, csv(writes), csv(other), writes[-1], other[-1]


def verify(c):
    slot(c, 'Game', 6, 0xA11CB0)
    census(c, {0x584AF0: (0x5849C2,), 0x57F470: (0xA13417,)})
    instructions(
        c,
        {
            0xA11CF2: 'mov dword ptr [eax + 0x374], ecx',
            0xA11D2E: 'mov eax, dword ptr [edx + 0x5c]',
            0xA11D45: 'mov eax, dword ptr [edx + 0x30]',
            0xA11D50: 'add ecx, 0xfd8',
            0xA11D77: 'cmp dword ptr [0x11b687c], 0',
            0xA11D80: 'cmp dword ptr [0x11b69a8], 0',
            0xA11D87: 'je 0xa11e2c',
            0xA11D90: 'mov al, byte ptr [edx + 0x1a58]',
            0xA11DA5: 'jne 0xa11de5',
            0xA11DAC: 'call 0xa01000',
            0xA11DB1: 'cmp eax, 2',
            0xA11DB4: 'je 0xa11de5',
            0xA11DB9: 'add edx, 1',
            0xA11DC0: 'call 0x5a8980',
            0xA11DD1: 'mov ecx, dword ptr [eax + 0x14]',
            0xA11DDD: 'mov eax, dword ptr [edx + 0x10]',
            0xA11DE5: 'mov dword ptr [ebp - 0x98], 0xffffffff',
            0xA11DEF: 'mov dword ptr [ebp - 0x7c], 0xffffffff',
            0xA11E0A: 'call 0x5a8b70',
            0xA11E1B: 'mov eax, dword ptr [edx + 0x14]',
            0xA11E24: 'mov edx, dword ptr [ecx + 0x10]',
            0xA11E36: 'call 0x5a8980',
            0xA11E47: 'mov edx, dword ptr [ecx + 0x14]',
            0xA11E53: 'mov ecx, dword ptr [eax + 0x10]',
            0xA11EF7: 'lea eax, [ebp - 0x98]',
            0xA11F01: 'call 0x5806e0',
            0xA11F06: 'cmp dword ptr [0x11b687c], 0',
            0xA11F0F: 'lea ecx, [ebp - 0x98]',
            0xA11F19: 'call 0x580780',
            0xA11F1E: 'cmp dword ptr [0x11b69a8], 0',
            0xA11F31: 'cmp eax, 2',
            0xA11F36: 'lea edx, [ebp - 0x6c]',
            0xA11F3D: 'call 0x5806e0',
            0xA11F42: 'lea eax, [ebp - 0x6c]',
            0xA11F49: 'call 0x580780',
            0x5806F0: 'add ecx, 0x68',
            0x5806F3: 'call 0x580710',
            0x5806FF: 'call 0x580780',
            0x580790: 'add ecx, 0x8c',
            0x580796: 'call 0x580710',
            0x5807FC: 'mov ecx, dword ptr [eax + 0x68]',
            0x580806: 'call 0x5852e0',
            0x58085C: 'mov ecx, dword ptr [eax + 0x8c]',
            0x580869: 'call 0x5852e0',
        },
    )
    instructions(
        c,
        {
            0xA1296B: 'call 0x5a8b70',
            0xA1297C: 'call 0x5a8bc0',
            0xA12991: 'mov ecx, dword ptr [eax + 0x18]',
            0xA12998: 'call 0x57b400',
            0xA129A3: 'push 0',
            0xA129A5: 'push 0',
            0xA129AA: 'mov eax, dword ptr [edx + 0x14]',
            0xA129B1: 'mov edx, dword ptr [ecx + 0x18]',
            0xA129B8: 'call 0x579380',
            0xA129C9: 'cmp dword ptr [ebp - 0x62e0], 0',
            0xA129D0: 'jne 0xa12abd',
            0xA129D6: 'cmp dword ptr [ebp - 0x9c], 0',
            0xA12AC0: 'add edx, 0x3e8',
            0xA12ACC: 'mov dword ptr [eax + 0x3c4], edx',
            0xA12AD5: 'add ecx, 1',
            0xA12ADF: 'add ecx, 8',
            0xA12AE2: 'call 0x4459c0',
            0xA12AEA: 'add edx, 1',
            0xA12AF4: 'add ecx, 0x14',
            0xA12AF7: 'call 0x4459c0',
            0xA12B05: 'mov edx, dword ptr [ecx + 0x10]',
            0xA12B08: 'mov dword ptr [eax + 0x20], edx',
            0xA12B14: 'mov edx, dword ptr [ecx + 0x1c]',
            0xA12B17: 'mov dword ptr [eax + 4], edx',
            0xA12B35: 'cmp dword ptr [ebp - 0x8304], 0xe',
            0xA12B53: 'mov eax, dword ptr [esi + eax*4 + 0x34]',
            0xA12B57: 'mov dword ptr [edx + ecx*4 + 0x34], eax',
            0xA12B66: 'mov eax, dword ptr [edx + 0x2b0]',
            0xA12B6C: 'mov dword ptr [ecx + 0x29c], eax',
            0xA12B7A: 'add ecx, 0x2e0',
            0xA12B90: 'call 0x5b94e0',
            0xA12B9D: 'add eax, 0x2a0',
            0xA12BB2: 'call 0x5b94e0',
            0xA12BB9: 'push 0x40',
            0xA12BBE: 'add ecx, 0x2e8',
            0xA12BCB: 'add edx, 0x2a0',
            0xA12BE1: 'call 0x5b9410',
            0xA12BE8: 'push 0x54',
            0xA12BED: 'add ecx, 0x328',
            0xA12BFA: 'add edx, 0x2e0',
            0xA12C10: 'call 0x5b9410',
            0xA12C15: 'push 0x230',
            0xA12C1D: 'add ecx, 0x6c',
            0xA12C27: 'add edx, 0x6c',
            0xA12C2B: 'call 0xfe0cc4',
            0xA12CAD: 'movzx ecx, byte ptr [eax + 0x2c8]',
            0xA12CBD: 'mov dword ptr [eax + 0x928], ecx',
            0xA12CC6: 'movzx edx, byte ptr [ecx + 0x2c9]',
            0xA12CD6: 'mov dword ptr [ecx + 0x92c], edx',
            0xA12E0D: 'add eax, 0x328',
            0xA12E1B: 'mov ecx, dword ptr [ecx + 0x30]',
            0xA12E1E: 'call 0x929330',
            0xA12E9A: 'mov ecx, dword ptr [edx + 0x2c]',
            0xA12E9D: 'call 0x917350',
            0xA133E9: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA133F5: 'cmp dword ptr [ebp - 0x8594], 2',
            0xA133FC: 'je 0xa13407',
            0xA133FE: 'cmp dword ptr [0x11b6c70], 0',
            0xA13410: 'push 0',
            0xA13412: 'push 1',
        },
    )
    instructions(
        c,
        {
            0x57B2C0: 'add ecx, 0x20',
            0x57B2C3: 'call 0x5852e0',
            0x57B2D4: 'cmp dword ptr [ebp - 4], 0',
            0x57B2E0: 'cmp eax, dword ptr [edx + 0x20]',
            0x57B2E3: 'jb 0x57b2ee',
            0x5793B8: 'call 0x57b2b0',
            0x5793E8: 'call 0x57b400',
            0x57940B: 'call 0x584540',
            0x579416: 'mov edx, dword ptr [ebp + 0xc]',
            0x579419: 'mov dword ptr [ecx], edx',
            0x579421: 'mov dword ptr [eax + 0x24], ecx',
            0x579424: 'cmp dword ptr [ebp + 0x10], 0',
            0x579428: 'jne 0x579493',
            0x57942A: 'push 0x9b8',
            0x57944E: 'call 0x579810',
            0x57947B: 'mov dword ptr [ecx + 0x28], edx',
            0x579484: 'mov dword ptr [ecx + 0x568], 1',
            0x579725: 'push 0x2f08',
            0x579745: 'call 0x916ef0',
            0x579772: 'mov dword ptr [ecx + 0x2c], edx',
            0x579775: 'push 0x1b4',
            0x579795: 'call 0x9289b0',
            0x5797C2: 'mov dword ptr [ecx + 0x30], edx',
            0x5797D1: 'mov dword ptr [ecx + 0x504], eax',
            0x916F2A: 'mov dword ptr [eax], 0x10a99e4',
            0x579856: 'mov dword ptr [eax], 0x1082624',
            0x5849A2: 'push 0x3c8',
            0x584CC2: 'mov byte ptr [edx + 0x3a8], 0',
            0x584CCC: 'mov byte ptr [eax + 0x3a9], 0',
            0x584CE0: 'mov dword ptr [edx + 0x3c0], 0',
            0x584D03: 'mov dword ptr [ecx + 0x3c4], 0',
        },
    )
    witnesses(
        c,
        {
            579361: '*((_DWORD *)m + 172) = *(_DWORD *)Src;',
            579363: '*((_DWORD *)m + 6) = *(_DWORD *)Src;',
            579365: '*((_DWORD *)m + 7) = *(_DWORD *)Src;',
            580487: '712',
            580489: '713',
            580493: '*((_DWORD *)v39 + 5) = *(_DWORD *)Src;',
            580495: '*((_DWORD *)v39 + 4) = *(_DWORD *)Src;',
            816504: '1014',
            816509: '11B687C',
            816512: '== 2',
            816514: '-1',
            816520: 'v180[0] = *((void **)i + 5);',
            816529: 'v176[0] = *((void **)i + 5);',
            816539: 'v176[0] = *((void **)i + 5);',
            816549: 'sub_5806E0',
            816554: 'sub_5806E0',
            816555: 'sub_580780',
            816803: 'sub_5A8B70',
            816806: 'v158 = sub_579380(v186, *((_DWORD *)i + 6), *((_DWORD *)i + 5), 0, 0);',
            816807: 'v158 == nullptr',
            816836: '< 14',
            816907: 'sub_917350',
            817017: 'v78 == 2',
            277710: 'sub_57B2B0',
            277717: 'sub_57B400',
            277720: 'sub_584540',
            277792: 'CLogicCharacter',
            277802: 'DGrpActor',
            696700: 'CRenderCharacter',
            277815: '1284',
            283578: '937',
            283580: '240',
            281339: 'sub_580780',
            281345: '*',
            281379: '26',
            281391: '35',
        },
    )


def report(c, record, check):
    verify(c)
    lookup = [
        '## 先分清是哪一位球員',
        '',
        'Game.v6 `A11CB0` 取 I（系統 v23）、球員管理物件（v12）。先選參照，後面才逐列建 P。先假設名字命中 R+20=3、首筆 R+20=2，讀 Q 不變。',
        '`5806E0` 複製到管理物件 +104，**還會呼 `580780` 寫 +140**。表中列出這段每次寫的首值，不含稍後的換人；空欄是沒取。',
        *table('687C', '69A8', '6744', 'Q', '用', '位置', '暫 A', '暫 B', '+104', '+140'),
    ]
    for inputs in product((0, 1), repeat=4):
        a, b, f, r = inputs
        q = 2 * r
        out = identity(a, b, f, q, 3, 2)
        record('opening-identities', a, b, f, q, *out)
        if q == 2 or a == 1 and b == 0:
            lookup.append(row(a, b, f, q, *('' if v is None else v for v in out[:-2])))
    lookup.extend(
        [
            '',
            '`11B687C` 或 `11B69A8` 開才檢查 I+6744 或 Q=2。改取首筆時 A 設 −1，首筆放 B；**只有後者開且 Q=2 才在尾端複製 B**。`5807F0` 與 `580850` 分問 +104、+140 的鍵，不是直接回首筆 P。',
            '兩次查名用 I+4056 的 +1。若沒查到，L816543–816548 還看介面 4 的物件，不能用命中例推論失敗路徑。',
        ]
    )
    records = [
        '## Room 的 R 不等於 Game 的 P',
        '',
        '[Room 名單](room-roster.md) 的 6017 操作 1、6030 完整臂提供左欄的寫點例，不推定先後。P 由 `57B2B0` 按鍵查，C=P+40 所指邏輯物件。右欄偏移為十進位；大小是目的寬度或明列參數。',
        *table('來源例', 'R+', '欄', '讀點', '目的', 'B', '處理', '寫／呼叫', 'C 行'),
    ]
    for op, src, name, read, p, inner, num, action, pc, line in COPIES:
        require(c.fn_at(read) == 0xA11CB0 and c.fn_at(pc) == c.fn(line), 'copy locations')
        record('opening-roster', op, src, name, f'{read:X}', p, inner, num, action, f'{pc:X}', line)
        dest = f'P+{p}' if inner is None else f'C+{inner}'
        records.append(row(op or '', src, name, f'{read:X}', dest, num or '', action, f'{pc:X}', line))
    records.extend(
        [
            '',
            '`A129B8` 的 579380 是 **R+24、R+20、0、0**。先用第 2 個參數查既有物件；鍵已存在、或第 1 個參數查不到型別可回 0。不是拿 R+696 的房間格號或 R+28 的臉碼作 P 的鍵。',
            '14 欄在 P+52…107；560 B 在 +108…667；位置另到 +668。旗組有 `5B94E0`、`5B9410`，不可當作又多讀了一次 6030。',
            *table('P+', '寫點', '初始化', '後續點', '行', '用途'),
        ]
    )
    for p, pc, init, use, line, what in [
        (40, 0x57947B, 0x57944E, 0xA12CBD, 277796, 'CLogicCharacter，R+712 → C+2344'),
        (44, 0x579772, 0x579745, 0xA12E9D, 277806, 'CRenderCharacter 主虛表，917350 也傳入 C'),
        (48, 0x5797C2, 0x579795, 0xA12E1E, 277814, '另存 C+1284，929330 使用 R+808'),
    ]:
        require(f'v24[{p // 4}] =' in c.lines[line], 'player object store')
        rec = (p, f'{pc:X}', f'{init:X}', f'{use:X}', line, what)
        record('opening-objects', *rec)
        records.append(row(*rec))
    records.extend(
        [
            '',
            '`584540` 分配 0x3C8（968）B，`584AF0` 初始 P+936、+937、+960 為 0。v6 後段 K=I+4760 為 2 或 `11B6C70` 開才呼 `57F470(1,0)`；[向量與 +937](opening-vectors.md) 和 [跳球時的 +960](opening-pairs.md) 分開。',
            '表：`opening-identities`、`opening-roster`、`opening-objects`。配到 [開場演出](opening-cast.md) 的是 P+44，並非用 P+960 查演出槽。另見 [P+44 的主虛表與復位](opening-render.md)。',
        ]
    )
    document('roster', '從 Room 成員到球員物件：參照鍵、隊和兩個角色', [lookup, records], check)
