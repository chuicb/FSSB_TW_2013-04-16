"""The fifth byte, +1744, J+20 and ball markers need not agree. Follow a single Game pop."""

from itertools import product
from typing import NamedTuple

from block_probe import document
from client import instructions, row, table
from creation_ui import witnesses
from passing_probe import hx
from step_probe import reals

TABLES = {
    'block-apply': 'value no local back sixth found exit C1424 C1744 other1744 B1360 C2196 set1341 set1339 C2228 C1908 C1844 turn Q12 Q36 Q48 J20 startVA',
    'block-j': 'no value old oldNo new newNo J0 J4 J12 J13 J20 D6896',
    'block-restore': 'sequence n B1360 value new1360 new2196 self1744 other1744 J20',
}
STARTS = {1: 0x50D319, 2: 0x50D5DB, 7: 0x50D5DB, 3: 0x50D694, 8: 0x50D8CD}
FALL = 0x50DA46


class Change(NamedTuple):
    me: int
    other: int | None  # Write; None means retain, not zero.
    b1360: int
    backup: int
    set1341: bool
    set1339: bool
    reaction: int | None
    turn: bool
    move: bool
    vectors: bool
    history: int
    start: int


def receive(
    no, value, *, local=True, found=True, back=False, sixth=0, swap=False, b1360=1, backup=0, reaction=-1
):
    """Stable lookups; side counters disabled. Stop if expected partner was not supplied for 2/7/8."""
    if not found and value in (2, 7, 8):
        return None
    me = value if value in STARTS else 0
    other = value if value in (1, 3, 8) else 0 if value not in STARTS and not local else None
    face = found and (value == 8 or not back and (value in (2, 7) or value != 3 and not local))
    set1339 = value > 0 and value != 5 and (no == 18 or sixth or value == 1 and swap and no == 8)
    if value in (2, 7):
        backup = b1360
    if value in (1, 2, 7, 8):
        b1360 = 0
    if value == 5:
        b1360 = backup
    return Change(
        me,
        other if found else None,
        b1360,
        backup,
        value > 0,
        bool(set1339),
        reaction if value in (2, 7, 8) else None,
        bool(face),
        value != 3,
        value in (1, 2, 7),
        int(me in (1, 2, 3, 8)),
        STARTS.get(value, FALL),
    )


def pair(old, no, value):
    # Group 19. 2/7 copy twice, once by hand and again by 52CF00.
    current = 19, no
    return (*(current if value in (2, 7) else old), *current)


def verify(c):
    instructions(
        c,
        {
            0x50CEF1: 'cmp dword ptr [ebp + 0x14], 0',
            0x50CF03: 'mov byte ptr [edx + 0x53d], 1',
            0x50CF0A: 'cmp dword ptr [ebp + 0x14], 5',
            0x50CF14: 'cmp eax, 0x12',
            0x50CF25: 'mov byte ptr [edx + 0x53b], 1',
            0x50CF2C: 'cmp dword ptr [ebp + 0x40], 0',
            0x50CF3E: 'mov byte ptr [ecx + 0x53b], 1',
            0x50D10E: 'mov edx, dword ptr [ebp + 0x44]',
            0x50D111: 'mov dword ptr [ecx + 0x8b4], edx',
            0x50D117: 'cmp dword ptr [ebp + 0x14], 1',
            0x50D151: 'mov dword ptr [edx + 0x550], 0',
            0x50D161: 'mov dword ptr [eax + 0x6d0], 1',
            0x50D174: 'mov dword ptr [ecx + 0x590], edx',
            0x50D186: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x50D19E: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x50D1B3: 'mov dword ptr [eax + 0x5dc], ecx',
            0x50D1C2: 'mov byte ptr [edx + 0x5e5], al',
            0x50D1C8: 'cmp dword ptr [0x11b68a8], 0',
            0x50D1DE: 'cmp edx, 8',
            0x50D1EF: 'mov byte ptr [ecx + 0x53b], 1',
            0x50D206: 'call 0x57b2b0',
            0x50D212: 'je 0x50d221',
            0x50D21C: 'call 0x52d2e0',
            0x50D22B: 'call 0x5813c0',
            0x50D247: 'call 0x57b2b0',
            0x50D255: 'cmp dword ptr [ebp + 0x44], 0',
            0x50D2A7: 'fstp dword ptr [ecx + 0x428]',
            0x50D2B3: 'add edx, 0x4bc',
            0x50D2D0: 'add ecx, 0x64c',
            0x50D2ED: 'add eax, 0x658',
            0x50D30B: 'fstp dword ptr [edx + 0x734]',
            0x50D319: 'call 0x49da90',
            0x50D323: 'cmp dword ptr [ebp + 0x14], 2',
            0x50D329: 'cmp dword ptr [ebp + 0x14], 7',
            0x50D369: 'mov ecx, dword ptr [edx + 0x550]',
            0x50D36F: 'mov dword ptr [eax + 0x894], ecx',
            0x50D381: 'mov dword ptr [eax + 0x550], 0',
            0x50D394: 'mov dword ptr [ecx + 0x590], edx',
            0x50D3A6: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x50D3BE: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x50D3D3: 'mov dword ptr [eax + 0x5dc], ecx',
            0x50D3E2: 'mov byte ptr [edx + 0x5e5], al',
            0x50D3F0: 'fstp dword ptr [ecx + 0x734]',
            0x50D400: 'call 0x5813c0',
            0x50D420: 'call 0x57b2b0',
            0x50D428: 'cmp dword ptr [ebp - 0x50], 0',
            0x50D43A: 'call 0xfe0cb2',
            0x50D449: 'mov eax, dword ptr [edx + 0x28]',
            0x50D45C: 'cmp dword ptr [ebp + 0x44], 0',
            0x50D494: 'fstp dword ptr [ecx + 0x428]',
            0x50D4A0: 'add edx, 0x4bc',
            0x50D4C7: 'call 0x57b2b0',
            0x50D4D8: 'mov dword ptr [eax + 0x6d0], ecx',
            0x50D4E8: 'call 0x5813c0',
            0x50D502: 'mov eax, dword ptr [edx + 0x28]',
            0x50D515: 'cmp dword ptr [ebp + 0x44], 0',
            0x50D556: 'fstp dword ptr [ecx + 0x428]',
            0x50D562: 'add edx, 0x4bc',
            0x50D582: 'mov dword ptr [ecx + 0x774], edx',
            0x50D58E: 'add eax, 0x64c',
            0x50D5AA: 'add edx, 0x658',
            0x50D5CE: 'call 0x52cf00',
            0x50D5DB: 'call 0x49da90',
        },
    )
    instructions(
        c,
        {
            0x50D5E5: 'cmp dword ptr [ebp + 0x14], 3',
            0x50D61D: 'mov dword ptr [ecx + 0x590], edx',
            0x50D629: 'mov dword ptr [eax + 0x6d0], 3',
            0x50D63B: 'fstp dword ptr [ecx + 0x734]',
            0x50D654: 'call 0x57b2b0',
            0x50D666: 'je 0x50d678',
            0x50D673: 'call 0x52d2e0',
            0x50D687: 'call 0x52cf00',
            0x50D694: 'call 0x49da90',
            0x50D69E: 'cmp dword ptr [ebp + 0x14], 8',
            0x50D6D9: 'mov dword ptr [edx + 0x550], 0',
            0x50D6EC: 'mov dword ptr [eax + 0x590], ecx',
            0x50D6FA: 'fstp dword ptr [edx + 0x734]',
            0x50D70D: 'call 0x5813c0',
            0x50D730: 'call 0x57b2b0',
            0x50D748: 'mov eax, dword ptr [edx + 0x28]',
            0x50D799: 'fstp dword ptr [ecx + 0x428]',
            0x50D7A5: 'add edx, 0x4bc',
            0x50D7CF: 'call 0x57b2b0',
            0x50D7EE: 'call 0x52d2e0',
            0x50D7FC: 'mov dword ptr [ecx + 0x6d0], edx',
            0x50D80F: 'call 0x5813c0',
            0x50D82C: 'mov ecx, dword ptr [eax + 0x28]',
            0x50D87F: 'fstp dword ptr [ecx + 0x428]',
            0x50D88B: 'add edx, 0x4bc',
            0x50D8AB: 'mov dword ptr [ecx + 0x774], edx',
            0x50D8C0: 'call 0x52cf00',
            0x50D8CD: 'call 0x49da90',
            0x50D8E0: 'mov dword ptr [edx + 0x590], eax',
            0x50D8EE: 'fstp dword ptr [ecx + 0x734]',
            0x50D903: 'call 0x52cf00',
            0x50D93A: 'call 0x5813c0',
            0x50D944: 'jne 0x50d9ed',
            0x50D95D: 'call 0x57b2b0',
            0x50D96F: 'je 0x50d9ed',
            0x50D996: 'push 0',
            0x50D9A1: 'call 0x52d2e0',
            0x50D9A6: 'cmp dword ptr [ebp + 0x44], 0',
            0x50D9E7: 'fstp dword ptr [ecx + 0x428]',
            0x50D9ED: 'cmp dword ptr [ebp + 0x14], 5',
            0x50DA05: 'mov edx, dword ptr [ecx + 0x894]',
            0x50DA0B: 'mov dword ptr [eax + 0x550], edx',
            0x50DA17: 'mov dword ptr [eax + 0x6d0], 0',
            0x50DA27: 'add ecx, 0x4bc',
            0x50DA46: 'call 0x49da90',
            0x52D2ED: 'mov dword ptr [eax + 0x6d0], ecx',
            0x52CF4A: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x52CF50: 'mov dword ptr [eax + 0x5d8], edx',
            0x52CF5C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x52CF62: 'mov byte ptr [eax + 0x5e4], dl',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
        },
    )
    instructions(
        c,
        {
            0x49DAD9: 'call 0x49b630',
            0x49DAE8: 'mov edx, dword ptr [ecx + 0x5d8]',
            0x49DAEE: 'mov dword ptr [ebp - 0x4c], edx',
            0x49DAF4: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x49DAFA: 'mov dword ptr [ebp - 0x48], ecx',
            0x49DB00: 'mov al, byte ptr [edx + 0x5e4]',
            0x49DB06: 'mov byte ptr [ebp - 0x40], al',
            0x49DB0C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x49DB12: 'mov byte ptr [ebp - 0x3f], dl',
            0x49DB17: 'fstp dword ptr [ebp - 0x1c]',
            0x49DB1D: 'cmp dword ptr [eax + 0x6d0], 1',
            0x49DB24: 'je 0x49db4a',
            0x49DB29: 'cmp dword ptr [ecx + 0x6d0], 2',
            0x49DB30: 'je 0x49db4a',
            0x49DB35: 'cmp dword ptr [edx + 0x6d0], 3',
            0x49DB3C: 'je 0x49db4a',
            0x49DB41: 'cmp dword ptr [eax + 0x6d0], 8',
            0x49DB48: 'jne 0x49db53',
            0x49DB4A: 'mov dword ptr [ebp - 0x38], 1',
            0x49DB53: 'mov dword ptr [ebp - 0x38], 0',
            0x49DB5D: 'fld dword ptr [0x1079ee4]',
            0x49DB67: 'fld1',
            0x49DB89: 'mov edx, dword ptr [eax + 0x138]',
            0x49DB8F: 'call edx',
            0x49DB98: 'add ecx, 0x4d0',
            0x49DB9E: 'call 0x5493e0',
        },
    )
    reals(c, {0x49DB5D: 0.10000000149011612})
    witnesses(
        c,
        {
            224360: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1341) = 1;',
            224365: 'if ( a16 != 0 )',
            224413: '*(_DWORD *)(this + 2228) = a17;',
            224419: '*(_DWORD *)(this + 1744) = 1;',
            224424: '*(_BYTE *)(this + 1509) = a4;',
            224429: 'sub_52D2E0(*(_DWORD **)(v43 + 40), 1);',
            224443: '*(_DWORD *)(this + 1212) = a6;',
            224446: '*(_DWORD *)(this + 1612) = a9;',
            224449: '*(_DWORD *)(this + 1624) = a12;',
            224457: '*(_DWORD *)(this + 2196) = *(_DWORD *)(*(_DWORD *)(this + 1488) + 1360);',
            224463: '*(_BYTE *)(this + 1509) = a4;',
            224470: ')(**(_DWORD **)(v37 + 40) + 140))(*(_DWORD *)(v37 + 40), v38);',
            224482: '*(_DWORD *)(this + 1744) = a5;',
            224496: '*(_DWORD *)(this + 1908) = a15;',
            224503: 'sub_52CF00(this, 19, a4);',
            224508: '*(_DWORD *)(this + 1744) = 3;',
            224512: 'sub_52D2E0(*(_DWORD **)(v33 + 40), 3);',
            224517: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) = 0;',
            224535: 'sub_52D2E0(*(_DWORD **)(v31 + 40), 8);',
            224549: '*(_DWORD *)(this + 1908) = a15;',
            224563: 'sub_52D2E0(*(_DWORD **)(v26 + 40), 0);',
            224573: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) = *(_DWORD *)(this + 2196);',
            224574: '*(_DWORD *)(this + 1744) = 0;',
            224578: 'return sub_49DA90((unsigned __int8 *)this, 0);',
            238274: '*(_DWORD *)(this + 1496) = *(_DWORD *)(this + 1500);',
            238277: '*(_BYTE *)(this + 1509) = a3;',
            238479: '*(this + 436) = a2;',
            175279: 'v4[0] = *((_DWORD *)this + 374);',
            175282: 'v6 = *(this + 1509);',
            175284: 'v7 = *((_DWORD *)this + 436) == 1',
            175287: '|| *((_DWORD *)this + 436) == 8;',
            175294: 'return sub_5493E0((_DWORD *)this + 308, v4);',
            281827: 'return *(_DWORD *)(this + 104) == **(_DWORD **)(a2 + 1256);',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('第五值', 'C+1744', '投者 +1744', 'B+1360', 'C+2196', '位置', '兩向量', 'J+20', '播段處')
    for val in range(9):
        q = receive(8, val)
        rows.append(
            row(
                val,
                q.me,
                '—' if q.other is None else q.other,
                q.b1360,
                q.backup,
                '寫' if q.move else '—',
                '寫' if q.vectors else '—',
                q.history,
                hx(q.start),
            )
        )
        for no, local, back, sixth, found in product((4, 8, 9, 18), *(range(2),) * 4):
            s = receive(no, val, local=local, found=found, back=back, sixth=sixth, swap=True)
            if s is None:
                record('block-apply', val, no, local, back, sixth, found, '缺對手', *(None,) * 16)
                continue
            record(
                'block-apply',
                val,
                no,
                local,
                back,
                sixth,
                found,
                '播',
                2 if found else 0,
                s.me,
                s.other,
                s.b1360,
                s.backup,
                int(s.set1341),
                int(s.set1339),
                back,
                s.reaction,
                0,
                int(s.turn),
                int(s.move),
                int(s.vectors),
                int(s.vectors),
                s.history,
                hx(s.start),
            )
        for no, old in product(range(1, 21), ((1, 19), (19, 19), (19, 8), (19, 4))):
            a, b, x, y = pair(old, no, val)
            record('block-j', no, val, *old, x, y, a, x, b, y, q.history, q.history)
    for seq, vals in [
        ('一敗', (1, 5)),
        ('二敗', (2, 5)),
        ('七敗', (7, 5)),
        ('二零', (2, 0)),
        ('七八', (7, 8)),
        ('二二敗', (2, 2, 5)),
        ('一三', (1, 3)),
        ('先三', (3, 1)),
    ]:
        ball, backup, other = 1, 0, 0
        for i, v in enumerate(vals, 1):
            q = receive(4 if v in (3, 5) else 17 if v == 8 else 10, v, b1360=ball, backup=backup)
            other = q.other if q.other is not None else other
            record('block-restore', seq, i, ball, v, q.b1360, q.backup, q.me, other, q.history)
            ball, backup = q.b1360, q.backup
    document(
        'apply',
        '有播放、有 J+20，還不一定有封阻',
        [
            [
                '`A18914 → 50CEC0`。關掉旁支統計，穩定查到兩人，首鍵為本機，B+1360 初值 1、C+2196 初值 0。— 表示**不寫**。各列獨立，值 4、6 等測讀者的預設臂，不等於 `11:1` 能產生。',
                *rows,
            ],
            [
                '## 讀的是哪一欄',
                '',
                '* Q+8 次鍵寫 C+1424，+1844 歸零，**Q+164** 寫 +2228。+1341 在第五值正時置 1；非 5 的正值若號 18 或 **Q+160** 非零，還置 B+1339；值 1、號 8、68A8 開也置。沒置不是清掉提案先寫的 1。',
                '* C+1212 來自 Q+12，唯 3 不寫；C+1612/1624 只在 1/2/7 由 Q+36/48 複製；+1908 只在 2/7/8 取 Q+64。2/7/8 都會取投者位置；前兩者背後旗零才轉，8 照轉。1、預設臂要非本機、查到且背後旗零才轉。**在寫新位置前**已算方向。',
                '* 1/3/8 會用 `52D2E0` 寫投者 +1744；預設臂只有**非本機**且找到人才清投者。2/7 不寫。表內 `local` 是 `5813C0`，F=0 且無回放時比 M+104 與 P+0。找不到對手，2/7/8 仍有取用對手的指令，不往下假算。',
                '* **5 不保證還原命中**。2/7 把 B+1360 備到 +2196，1 不備。5 只把當時的 +2196 複回去。`block-restore` 逐步只看這些套用，不插通知或片尾。',
            ],
            [
                '## 組號與歷史',
                '',
                '`49DA90` 由 +1496/1500、+1508/1509 記 J+0/4、+12/13，+48 歸零。1 分支手抄組號；2/7 先手抄再 `52CF00`，所以歷史的前組號也會是新組號。3、8 及預設只呼後者一次。`block-j` 給四種呼入時的舊組號，**不是按鍵前的組號**。',
                '',
                '`49DB1D…49DB53` 以 C+1744 ∈ {1,2,3,8} 寫布林 J+20。**7 也是零**。`49DB8F` 呼 C.v78（倍率 1、過渡 .1f），`49DB9E` 才將 J 加到 +1232。`D+6876+20` 是 +6896，不是 C 的欄位。見[畫面](block-render.md)與[實際邏輯通知](block-notices.md)。',
            ],
        ],
        check,
    )
