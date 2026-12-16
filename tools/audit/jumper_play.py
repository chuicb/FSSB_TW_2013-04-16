"""Reconstruct J from actual adjacent loads/stores and follow the two independent selectors."""

from client import instructions, require, row, table
from creation_ui import witnesses
from jumper_probe import CHOOSE, NAME, SHOT, document
from opening_probe import string
from passing_probe import CHAR, hx, indexed, slots
from passing_records import stores
from passing_timing import LISTS
from releases import query_time
from steal_clips import candidates
from step_probe import reals
from step_render import D

TABLES = {
    'jumper-play': 'object groupArm noArm selector play slot speed transition loop',
    'jumper-history': 'base J D width from load store',
    'jumper-clip': 'list group no name source index frames rate offset eventOffset atom raw fraction position seconds a9',
}


def history(code):
    fields = stores(code, 0x9C)
    expected = {0: 1496, 4: 1500, 12: 1508, 13: 1509, 32: 1360, 36: 1364, 40: 1368, 48: None}
    require({k: v[0] for k, v in fields.items()} == expected, 'J stores')
    for offset, (src, width, read, write) in sorted(fields.items()):
        require(width == (1 if offset in (12, 13) else 4), 'J width')
        field = '零' if src is None else ('B' if 32 <= offset <= 40 else 'C') + str(src)
        yield offset, 6876 + offset, width, field, hx(read), hx(write)


def verify(c, motions):
    slots(c, CHAR, {78: 0x534ED0, 11: 0xB40680})
    slots(c, D, {23: 0x919710, 11: 0xB40680, 25: 0x91B7D0})
    (s,) = motions[SHOT]
    require(
        (s.name, s.aux, s.line, s.va, s.condition) == (NAME, 0, 134523, 0x440838, 'direct')
        and string(c, 0x440830) == s.name,
        'selector',
    )
    require((indexed(c, 0x4444A8, 10), indexed(c, 0x444E54, 2)) == (0x4407C2, 0x440830), '11:3')
    require(
        (indexed(c, 0x539E94, 10, 0x539EDC), indexed(c, 0x539F60, 1, 0x539F8C)) == (0x5362DA, 0x537B88),
        'v78 default',
    )
    require(
        indexed(c, 0x91AC30, 10) == 0x919B3C and indexed(c, 0x921C04, 2, 0x921C74) == 0x921ACA, 'D 11 and tail'
    )
    instructions(
        c,
        {
            0x43E5A9: 'sub ecx, 1',
            0x43E5C5: 'jmp dword ptr [edx*4 + 0x4444a8]',
            0x4407D1: 'sub ecx, 1',
            0x4407F0: 'jmp dword ptr [edx*4 + 0x444e54]',
            0x440830: 'push 0x107688c',
            0x440838: 'call 0x4459c0',
            0x44083D: 'mov dword ptr [ebp - 0x1c], 0',
            0x440844: 'cmp dword ptr [ebp + 0x14], 0',
            0x440850: 'mov dword ptr [edx], eax',
            0x49D5C8: 'lea ecx, [ebp - 0x9c]',
            0x49D5CE: 'call 0x49b630',
            0x49D62D: 'mov eax, dword ptr [edx + 0x5d0]',
            0x49D642: 'mov eax, dword ptr [edx + 0x5d0]',
            0x49D657: 'mov eax, dword ptr [edx + 0x5d0]',
            0x49D666: 'push 0',
            0x49D669: 'fld dword ptr [0x1079ee4]',
            0x49D673: 'fld1',
            0x49D67E: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x49D68C: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x49D6A1: 'mov eax, dword ptr [edx + 0x138]',
            0x49D6A7: 'call eax',
            0x49D7AA: 'lea ecx, [ebp - 0x9c]',
            0x49D7B7: 'add ecx, 0x4d0',
            0x49D7BD: 'call 0x5493e0',
            0x534F74: 'movzx ecx, byte ptr [eax + 0x539edc]',
            0x534F7B: 'jmp dword ptr [ecx*4 + 0x539e94]',
            0x5362DA: 'movzx eax, byte ptr [ebp + 0xc]',
            0x5362EA: 'sub ecx, 2',
            0x5362F3: 'cmp dword ptr [ebp - 0xbdc], 0xc0',
            0x536309: 'movzx eax, byte ptr [edx + 0x539f8c]',
            0x536310: 'jmp dword ptr [eax*4 + 0x539f60]',
            0x537B88: 'lea eax, [ebp - 0x2ec]',
            0x537B9F: 'call 0x43e550',
            0x537BBA: 'cmp dword ptr [ebp - 0x2e8], 0',
            0x537BC1: 'jne 0x537cec',
            0x537BD4: 'call 0x5450c0',
            0x537BDE: 'je 0x537c66',
            0x537C7F: 'call 0xb323e0',
            0x537C9B: 'fldz',
            0x537CA1: 'fldz',
            0x537CA6: 'push 0',
            0x537CA9: 'fld dword ptr [0x1079ee4]',
            0x537CB3: 'fld1',
            0x537CC7: 'mov eax, dword ptr [edx + 0x600]',
            0x537CCE: 'push 0',
            0x537CDE: 'mov eax, dword ptr [edx + 0x2c]',
            0x537CE1: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x54B9ED: 'mov ecx, 0x10',
            0x54B9F5: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x9198AE: 'call 0xb8ff30',
            0x9199F5: 'add edi, 0x1adc',
            0x9199FB: 'mov ecx, 0x10',
            0x919A00: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x919A40: 'mov eax, dword ptr [edx + 0x1ae0]',
            0x919A52: 'sub ecx, 1',
            0x919A6E: 'jmp dword ptr [edx*4 + 0x91ac30]',
            0x919B42: 'call 0x920080',
            0x9200BB: 'cmp ecx, 0x8f',
            0x9200C1: 'jne 0x9200e1',
            0x9200FA: 'sub edx, 0x49',
            0x920103: 'cmp dword ptr [ebp - 0x164], 0x17',
            0x92010A: 'ja 0x92089d',
            0x9208AD: 'push 0xb',
            0x9208B3: 'call 0x43e550',
            0x9208F1: 'fld1',
            0x920905: 'call 0x926870',
            0x920934: 'cmp dword ptr [eax + 0x1ad8], 0',
            0x920950: 'call 0x915b70',
            0x9209F1: 'sub eax, 1',
            0x920A10: 'movzx edx, byte ptr [ecx + 0x921c74]',
            0x920A17: 'jmp dword ptr [edx*4 + 0x921c04]',
            0x926902: 'fldz',
            0x926908: 'fldz',
            0x92690D: 'push 0',
            0x926913: 'fld dword ptr [edx + 0x1b2c]',
            0x92691D: 'fld dword ptr [ebp + 0xc]',
            0x92692A: 'mov edx, dword ptr [ecx + 0x71c]',
            0x926931: 'push 0',
            0x926936: 'call 0xb40680',
        },
    )
    witnesses(
        c,
        {
            134523: 'sub_4459C0((int)v5, "B_STAND_3SECOND_SHOOT_1");',
            134525: '*a4 = 0;',
            175150: 'v114[0] = *(this + 374);',
            175154: 'v120 = 0.0;',
            175155: 'v117 = *(_DWORD *)(*(this + 372) + 1360);',
            175156: 'v118 = *(_DWORD *)(*(this + 372) + 1364);',
            175157: 'v119 = *(_DWORD *)(*(this + 372) + 1368);',
            175179: 'return sub_5493E0(this + 308, v114);',
            243712: 'if ( sub_5450C0(11, a3) )',
            243729: 'v100 = sub_B323E0(&v272, (char *)v405[0]);',
            243736: '1.0,',
            243737: '0.1f,',
            250100: 'if ( a1 == 11 )',
            250101: 'a2 == 175 || a2 == 176 || a2 == 180 || a2 == 184 || a2 == 185;',
            702120: 'sub_43E550(v189, 11, *(unsigned __int8 *)(this + 6889), nullptr);',
            702124: 'sub_926870(this, *v84, 1.0);',
            702134: 'sub_915B70(*(_BYTE **)(this + 6872), 0);',
            704510: ')(this + 1820), a2, a3, *(float *)(this + 6956), 0, 0.0, 0.0);',
        },
    )
    reals(c, {0x49D669: 0.1, 0x537CA9: 0.1})


def report(c, idx, motions, record, check):
    verify(c, motions)
    rows = []
    for data in history([r for r in c.asm(CHOOSE) if 0x49D5DA <= r[0] < 0x49D666]):
        record('jumper-history', '9C', *data)
        rows.append(row(*data))
    for data in [
        ('C', '5362DA', '537B88', '537B9F', '537CE1', 1536, 1, '.1f', 0),
        ('D', '919B3C', '92089D', '9208B3', '926936', 1820, 1, 'D6956', 0),
    ]:
        record('jumper-play', *data)
    clips = {}
    anim = []
    for tag in LISTS:
        options, q = candidates(idx, tag, NAME)
        require(len(options) == 1 and q.frames == 42 and len(q.events) == 1, '11:3 SAP match')
        (e,) = q.events
        require(e.name == 'ShootOut' and e.raw.hex() == '6edbb63e', '11:3 event')
        secs = q.event_time(e.name)
        a9 = query_time(secs)
        offset = q.offset + 65 + 342 + 4
        record(
            'jumper-clip',
            tag,
            *SHOT,
            NAME,
            q.source,
            q.index,
            q.frames,
            int(q.rate),
            q.offset,
            offset,
            e.name,
            e.raw.hex(),
            *(format(v, '.9g') for v in (e.fraction, e.fraction * q.frames, secs, a9)),
        )
        anim.append(row(tag, q.key, q.offset, offset, e.raw.hex(), format(secs, '.9g'), format(a9, '.9g')))
        clips[tag] = q
    document(
        'play',
        '同選 11:3，C 先播，D 要等紀錄',
        [
            [
                '## 名字後面還有一個 0',
                '',
                '`43E550` 的組 11 到 `4407C2`，子號 3 到 `440830`，直接取 **`'
                + NAME
                + '`**。非空第四參數才寫 0。這個值在 C.v78 的預設臂正好有用：`537BBA` 比 0，`5450C0(11,3)` 也假，經 `537C66` 而非前面的零過渡臂。',
                '',
                '* `49D6A7` 的 v78 走 `5362DA → 537B88`。`537CE1` 呼 C.v11，取 C+1536、倍率 1、過渡 .1f、不循環。`49D7A8` 可在此後才出現。',
                '* `49D5CE` 先建 J，`49D7BD` 才把它排入 C+1232。核 EBP−9C 後相鄰讀寫。D.v23 先推舊段再抄 **64 B**，至 D+6876。這些是當時的球欄快照，沒有 B+1304 指標或 B+1372 分值。',
                *table('J+', 'D+', '寬', '來源', '讀', '寫'),
                *rows,
                '',
                '* D+6880 查表到 `919B42 → 920080`，號 3 不在 73…96，`92089D` 再選同名；`920905 → 926870 → 926936` 用 D+1820、倍率 1、不循環。過渡來自 **D+6956**，不是初置 .1 的 J+56。見[blendIn](step-spatial.md)。如果 D+6872 已有 V 還清 V+2124；3 不走 143 的主動取 V。',
            ],
            [
                '## 兩張清單各一筆',
                '',
                '各 42 格、每秒 30 格，只有一項 `ShootOut`，沒有被抄或抄人的 `StealIn`。偏移從各自解出的 SAP 起算，raw 是比例的四個原 byte。`a9` 是[查詢](court-events.md)所得 1007 寫端候選，不是[通知](jumper-notices.md)的排程參數。',
                *table('清單', '來源', '段', '事件', 'raw', '原秒', 'a9'),
                *anim,
            ],
        ],
        check,
    )
    return clips
