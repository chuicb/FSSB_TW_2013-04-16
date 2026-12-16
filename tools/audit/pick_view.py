"""What the render ball samples at its own v23, not where a particular frame was displayed."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import census, compact, slot, string
from passing_probe import CHAR, hx, slots
from pick_history import visual
from pick_probe import BALL, SYSTEM, document
from room_entry import resource
from step_probe import reals

TABLES = {
    'pick-pointers': 'object writeVA offset source viaVA',
    'pick-view': 'B1272 V1904 linked has1916 queryOK timeReached position viaVA after1904 archive1812',
    'pick-relink': 'state J20 order before1812 before1904 source viaVA historyActor after1812 after1904 nextSource',
    'pick-mark': 'F flag6A24 B1304 check5DED00 B1341 B1348 B1344 UI arg callVA',
    'pick-retain': 'dt step markerBefore timeBefore after2117 after2120 cleared historyCount oldestTTL removed',
}
RENDER_BALL = 0x10A975C


class Choice(NamedTuple):
    source: str
    via: int | None
    mode: int
    capture: bool = False


def source(state, mode, linked, *, curve=False, ok=False, reached=False):
    """At 9154DF only. A None site means no v18 here, not an instruction to zero a position."""
    if state == 2:
        return Choice('B+1212', 0x915535, 3)
    if mode == 0 and linked:
        return Choice('D 的 BALL', 0x9155B6, 0, True)
    if mode == 2 and curve:
        return Choice('解', 0x915629, 2) if ok else Choice('無', None, 3)
    if mode == 1:
        return Choice('內插', 0x915704 if reached else 0x9156BB, 1)
    return Choice('無', None, mode)


def order(state, flag, first):
    """Begin with V still referring to 7 and mode 3 after a loose step. D2 has no previous link."""
    v = visual('J', flag, False, 7)
    mode = 0 if v.reset == 0 else 3
    actor, before = (v.owner, mode) if first else (7, 3)
    choice = source(state, before, True)
    after = 0 if not first and v.reset == 0 else choice.mode
    return actor, before, choice, v.owner, after, source(state, after, True)


def mark(enabled, present, special, other, high):
    """480730, assuming a system and a V. The two checks on a non-null +1304 give stable results."""
    flag = int(high or enabled and present and special)
    if high or (present and special and not other):
        return flag, None
    return flag, 0x480A78 if present else 0x480A95


def retain(armed, time, history, dt):
    """One ordinary tail. Append a 10 before aging all nodes; trim only the strictly negative prefix."""
    dt = single(dt)
    require(dt > 0, 'positive step')
    times = tuple(single(single(x) - dt) for x in (*history, 10))
    start = next((i for i, x in enumerate(times) if x >= 0), len(times))
    time = single(single(time) + dt) if armed else time
    clear = bool(armed and time > 2)
    # 916950(...,0) does not itself store zero at +2120.
    return bool(armed and not clear), time, times[start:], clear, start


def verify(c):
    slot(c, 'Game', 1, 0xA0C6D0)
    slot(c, 'Game', 13, 0xA0B870)
    slots(c, SYSTEM, {11: 0xB24F80, 12: 0xB24FA0})
    slots(c, 0x10BA2D0, {10: 0xB1FFB0})
    slots(c, CHAR, {59: 0x483E70})
    slots(c, BALL, {35: 0x47C800})
    slots(c, RENDER_BALL, {18: 0xB47E40, 23: 0x914780, 37: 0xB46560})
    require(
        resource(c, 0xA0C7C6, 0, 10) == 'dword ptr [ebp - 0x40]'
        and resource(c, 0x5E31DF, 0, 10) == 'dword ptr [ebp - 0x9c]',
        'same resource lookup',
    )
    census(c, {0x915BB0: (0x92523B,), 0x916950: (0x480A78, 0x480A95, 0x9146D2, 0x915A57)})
    require(all(string(c, x) == 'BALL' for x in (0x9147CE, 0x9149D3, 0x91555A)), 'ball bone')
    instructions(
        c,
        {
            0xA44FCF: 'add ecx, 0x118',
            0xA44FD5: 'call 0x47f9d0',
            0xA0C7B1: 'mov eax, dword ptr [edx + 0x374]',
            0xA0C7DE: 'mov ecx, dword ptr [ebp - 0x40]',
            0xA0C7E1: 'add ecx, 0x118',
            0xA0C7ED: 'mov dword ptr [edx + 0x88], ecx',
            0xA0C7F9: 'mov ecx, dword ptr [eax + 0x88]',
            0xA0C7FF: 'call 0x480520',
            0xA0BF00: 'call 0x57b3c0',
            0xA0BF11: 'call 0x57b3e0',
            0xA0BF1D: 'je 0xa0c1ab',
            0xA0BF4E: 'mov ecx, dword ptr [ebp - 0x160]',
            0xA0BF54: 'add ecx, 0x8c',
            0xA0BF5A: 'push ecx',
            0xA0BF61: 'mov eax, dword ptr [edx + 0x88]',
            0xA0BF67: 'push eax',
            0xA0BF6E: 'push ecx',
            0xA0BF75: 'mov eax, dword ptr [edx + 0x374]',
            0xA0BF7B: 'push eax',
            0xA0BF7F: 'mov edx, dword ptr [ecx + 0x28]',
            0xA0BF85: 'mov ecx, dword ptr [eax + 0x28]',
            0xA0BF8A: 'mov eax, dword ptr [edx + 0xec]',
            0xA0BF90: 'call eax',
            0x483E7C: 'mov ecx, dword ptr [ebp + 8]',
            0x483E7F: 'mov dword ptr [eax + 0x57c], ecx',
            0x483E88: 'mov eax, dword ptr [ebp + 0xc]',
            0x483E8B: 'mov dword ptr [edx + 0x5cc], eax',
            0x483E94: 'mov edx, dword ptr [ebp + 0x10]',
            0x483E97: 'mov dword ptr [ecx + 0x5d0], edx',
            0x483EA0: 'mov ecx, dword ptr [ebp + 0x14]',
            0x483EA3: 'mov dword ptr [eax + 0x5d4], ecx',
            0x5E3199: 'cmp dword ptr [eax + 0x1284], 0x40',
            0x5E31A0: 'jne 0x5e31cc',
            0x5E3226: 'mov ecx, dword ptr [ebp - 0x9c]',
            0x5E322C: 'add ecx, 0x118',
            0x5E3232: 'mov dword ptr [ebp - 0x98], ecx',
            0x5E3264: 'mov edx, dword ptr [ebp - 0x98]',
            0x5E326A: 'push edx',
            0x5E3276: 'call eax',
            0x5E327A: 'call 0x5816c0',
            0x581D61: 'call 0x913b50',
            0x581D94: 'mov dword ptr [eax + 0xb0], ecx',
            0x581DB2: 'mov eax, dword ptr [ebp + 8]',
            0x581DB5: 'push eax',
            0x581DBC: 'mov edx, dword ptr [ecx + 4]',
            0x581DBF: 'push edx',
            0x581DC6: 'mov ecx, dword ptr [eax + 0xb0]',
            0x581DCC: 'call 0x913e60',
            0x913ED8: 'mov ecx, dword ptr [ebp + 0xc]',
            0x913EDB: 'mov dword ptr [eax + 0x71c], ecx',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x595A53: 'call 0xb39150',
            0xB391D1: 'call eax',
            0x9226E0: 'call 0x9251f0',
            0x925214: 'call 0x57f3b0',
            0x92521C: 'mov dword ptr [ecx + 0x1ad8], eax',
            0x915BBD: 'mov dword ptr [eax + 0x714], ecx',
            0x9226F0: 'call 0x9163b0',
            0x9163E1: 'mov dword ptr [eax + 0x770], 0',
        },
    )
    instructions(
        c,
        {
            0x9147B4: 'movzx ecx, byte ptr [eax + 0x844]',
            0x9147BD: 'je 0x914838',
            0x9147C5: 'cmp dword ptr [edx + 0x718], 0',
            0x9147CC: 'je 0x914833',
            0x91480D: 'mov ecx, dword ptr [ecx + 0x718]',
            0x914813: 'call 0xb3ae20',
            0x91482A: 'call edx',
            0x914833: 'jmp 0x915a5c',
            0x91483E: 'movzx ecx, byte ptr [eax + 0x828]',
            0x914847: 'je 0x914bcd',
            0x914856: 'fmul dword ptr [edx + 0x830]',
            0x91486E: 'fstp dword ptr [ecx + 0x82c]',
            0x914881: 'mov eax, dword ptr [edx + 0x81c]',
            0x914949: 'jp 0x914bc3',
            0x9149A5: 'call eax',
            0x914A21: 'call 0xb3ae20',
            0x914A38: 'call eax',
            0x914BBF: 'call eax',
            0x914BC8: 'jmp 0x915a5c',
            0x914D18: 'fld dword ptr [ecx + 0x80c]',
            0x914D27: 'fstp dword ptr [edx + 0x80c]',
            0x914D33: 'fld dword ptr [eax + 0x810]',
            0x914D42: 'fstp dword ptr [ecx + 0x810]',
            0x914D4E: 'cmp dword ptr [edx + 0x77c], 0',
            0x914D55: 'je 0x9154d3',
            0x914DB8: 'call 0x5de830',
            0x914DC2: 'je 0x9154b3',
            0x9154AE: 'jmp 0x914d71',
            0x9154CE: 'call 0x447650',
            0x9154D9: 'mov edx, dword ptr [ecx + 0x71c]',
            0x9154DF: 'cmp dword ptr [edx + 0x4f8], 2',
            0x9154E6: 'jne 0x91553c',
            0x9154EE: 'mov dword ptr [ecx + 0x770], 3',
            0x915505: 'mov ecx, dword ptr [eax + 0x71c]',
            0x915511: 'mov eax, dword ptr [edx + 0x71c]',
            0x91551B: 'mov eax, dword ptr [edx + 0x8c]',
            0x915521: 'call eax',
            0x915523: 'push eax',
            0x915532: 'mov eax, dword ptr [edx + 0x48]',
            0x915535: 'call eax',
            0x915537: 'jmp 0x915706',
            0x47C80A: 'add eax, 0x4bc',
            0x47C814: 'mov dword ptr [ecx], edx',
            0x47C819: 'mov dword ptr [ecx + 4], edx',
            0x47C81F: 'mov dword ptr [ecx + 8], eax',
            0x915542: 'cmp dword ptr [ecx + 0x770], 0',
            0x915549: 'jne 0x9155c4',
            0x915551: 'cmp dword ptr [edx + 0x714], 0',
            0x915558: 'je 0x9155bf',
            0x915599: 'mov ecx, dword ptr [ecx + 0x714]',
            0x91559F: 'call 0xb3ae20',
            0x9155A4: 'push eax',
            0x9155B3: 'mov edx, dword ptr [eax + 0x48]',
            0x9155B6: 'call edx',
            0x9155BF: 'jmp 0x915706',
            0x9155CA: 'cmp dword ptr [eax + 0x770], 2',
            0x9155D1: 'jne 0x915642',
            0x9155D9: 'cmp dword ptr [ecx + 0x77c], 0',
            0x9155E0: 'je 0x91563d',
            0x9155F0: 'fld dword ptr [eax + 0x810]',
            0x915605: 'call 0x5de030',
            0x91560F: 'je 0x91562d',
            0x915629: 'call eax',
            0x915633: 'mov dword ptr [ecx + 0x770], 3',
            0x915648: 'cmp dword ptr [edx + 0x770], 1',
            0x91564F: 'jne 0x915706',
            0x91565B: 'fld dword ptr [eax + 0x80c]',
            0x915667: 'fld dword ptr [ecx + 0x7e8]',
            0x915671: 'test ah, 0x41',
            0x915674: 'jne 0x9156bf',
            0x91567D: 'fld dword ptr [edx + 0x80c]',
            0x9156A7: 'call edx',
            0x9156BB: 'call eax',
            0x9156C6: 'fld dword ptr [ecx + 0x7e8]',
            0x9156F0: 'call eax',
            0x915704: 'call eax',
            0x9157BF: 'movzx edx, byte ptr [ecx + 0x84d]',
            0x9157C8: 'je 0x9157f6',
            0x9157EE: 'mov edx, dword ptr [eax + 0x94]',
            0x9157F4: 'call edx',
            0xB47E76: 'mov ecx, dword ptr [eax + 0x70]',
            0xB47E79: 'and ecx, 0x10000',
            0xB47E7F: 'je 0xb48113',
            0xB47E8E: 'and eax, 0x18',
            0xB47E91: 'je 0xb48113',
            0xB48119: 'mov ecx, dword ptr [eax + 0x70]',
            0xB4811C: 'and ecx, 0x18',
            0xB4811F: 'je 0xb483e8',
            0xB483EE: 'add ecx, 0xc',
            0xB483FD: 'mov eax, dword ptr [ebp + 8]',
            0xB48402: 'fstp dword ptr [edx + 0x54]',
            0xB48411: 'fstp dword ptr [ecx + 0x58]',
            0xB48420: 'fstp dword ptr [eax + 0x5c]',
            0xB4842E: 'mov dword ptr [eax], ecx',
            0xB48433: 'mov dword ptr [eax + 4], ecx',
            0xB48439: 'mov dword ptr [eax + 8], edx',
        },
    )
    instructions(
        c,
        {
            0x48077D: 'mov byte ptr [eax + 0x540], 0',
            0x480784: 'cmp dword ptr [0x11b6a24], 0',
            0x48078B: 'je 0x4807c1',
            0x480793: 'cmp dword ptr [ecx + 0x518], 0',
            0x48079A: 'je 0x4807c1',
            0x4807A8: 'call 0x5ded00',
            0x4807B2: 'je 0x4807c1',
            0x4807BA: 'mov byte ptr [ecx + 0x540], 1',
            0x4807C7: 'movzx eax, byte ptr [edx + 0x544]',
            0x4807D0: 'je 0x4807df',
            0x4807D8: 'mov byte ptr [ecx + 0x540], 1',
            0x48088F: 'cmp dword ptr [ecx + 0x574], 0',
            0x480896: 'je 0x480a9a',
            0x4808D0: 'cmp dword ptr [ebp - 0xc], 0',
            0x4808FB: 'push 5',
            0x480918: 'cmp dword ptr [ebp - 0xc], 0x10',
            0x480943: 'push 0x3c',
            0x480982: 'push 0x34',
            0x4809A6: 'mov dword ptr [ebp - 4], 0xffffffff',
            0x4809AD: 'push 4',
            0x4809BA: 'call 0xfe0cc4',
            0x4809C8: 'add ecx, 4',
            0x4809E7: 'push 0xa',
            0x4809F1: 'mov edx, dword ptr [eax + 0xa0]',
            0x4809F7: 'call edx',
            0x480A15: 'mov eax, dword ptr [edx + 0x30]',
            0x480A1C: 'call 0x57f3b0',
            0x480A24: 'cmp dword ptr [ebp - 0x10], 0',
            0x480A28: 'je 0x480a9a',
            0x480A30: 'cmp dword ptr [ecx + 0x518], 0',
            0x480A37: 'je 0x480a7f',
            0x480A45: 'call 0x5ded00',
            0x480A4F: 'je 0x480a62',
            0x480A57: 'movzx edx, byte ptr [ecx + 0x53d]',
            0x480A60: 'je 0x480a7d',
            0x480A68: 'movzx ecx, byte ptr [eax + 0x544]',
            0x480A71: 'jne 0x480a7d',
            0x480A73: 'push 1',
            0x480A85: 'movzx eax, byte ptr [edx + 0x544]',
            0x480A8E: 'jne 0x480a9a',
            0x480A90: 'push 1',
            0x91695A: 'mov cl, byte ptr [ebp + 8]',
            0x91695D: 'mov byte ptr [eax + 0x845], cl',
            0x916966: 'movzx eax, byte ptr [edx + 0x845]',
            0x91696F: 'je 0x91697e',
            0x916974: 'fldz',
            0x916976: 'fstp dword ptr [ecx + 0x848]',
            0x91697C: 'jmp 0x916998',
            0x916993: 'call 0xba4ab0',
            0x915A10: 'movzx edx, byte ptr [ecx + 0x845]',
            0x915A19: 'je 0x915a5c',
            0x915A21: 'fld dword ptr [eax + 0x848]',
            0x915A27: 'fadd dword ptr [ebp + 8]',
            0x915A30: 'fstp dword ptr [ecx + 0x848]',
            0x915A3C: 'fld dword ptr [edx + 0x848]',
            0x915A42: 'fcomp qword ptr [0x111e350]',
            0x915A4A: 'test ah, 0x41',
            0x915A4D: 'jne 0x915a5c',
            0x915A4F: 'push 0',
            0x915A69: 'call 0xb8ff30',
        },
    )
    instructions(
        c,
        {
            0x9157F6: 'fld dword ptr [0x107cf14]',
            0x9157FC: 'fstp dword ptr [ebp - 0x44]',
            0x915805: 'add eax, 0xc',
            0x91580A: 'mov dword ptr [ebp - 0x40], ecx',
            0x915810: 'mov dword ptr [ebp - 0x3c], edx',
            0x915816: 'mov dword ptr [ebp - 0x38], eax',
            0x91581F: 'cmp dword ptr [ecx + 0x770], 0',
            0x915826: 'jne 0x915839',
            0x91582E: 'mov eax, dword ptr [edx + 0x714]',
            0x915834: 'mov dword ptr [ebp - 0x34], eax',
            0x915839: 'mov dword ptr [ebp - 0x34], 0',
            0x915846: 'add ecx, 0x81c',
            0x915872: 'mov dword ptr [ebp - 0x208], edx',
            0x915878: 'lea eax, [ebp - 0x44]',
            0x91587B: 'push eax',
            0x915882: 'push ecx',
            0x915889: 'call 0x916be0',
            0x916BF2: 'push ecx',
            0x916C01: 'call 0x916d40',
            0x916C46: 'add eax, 1',
            0x916C4C: 'mov dword ptr [ecx + 4], eax',
            0x916C55: 'mov dword ptr [edx + 4], eax',
            0x916C67: 'mov dword ptr [eax], ecx',
            0x916D71: 'push 1',
            0x916D73: 'call 0x916e70',
            0x916D9D: 'add edx, 8',
            0x916DA8: 'call 0x916e10',
            0x916E30: 'mov dword ptr [eax], ecx',
            0x916E35: 'mov dword ptr [eax + 4], ecx',
            0x916E3B: 'mov dword ptr [eax + 8], ecx',
            0x916E41: 'mov dword ptr [eax + 0xc], ecx',
            0x916E47: 'mov dword ptr [eax + 0x10], edx',
            0x916E98: 'imul eax, eax, 0x1c',
            0x9158C7: 'mov dword ptr [ebp - 0x30], ecx',
            0x915924: 'je 0x915947',
            0x915929: 'add ecx, 8',
            0x91593A: 'fsub dword ptr [ebp + 8]',
            0x915943: 'fstp dword ptr [eax]',
            0x915945: 'jmp 0x9158cc',
            0x91594F: 'cmp dword ptr [ecx + 0x820], 0',
            0x91595E: 'jne 0x915a0a',
            0x91596A: 'mov edx, dword ptr [ecx + 0x81c]',
            0x91597C: 'mov ecx, dword ptr [eax]',
            0x915996: 'fld dword ptr [eax + 8]',
            0x915999: 'fcomp qword ptr [0x111e340]',
            0x9159A1: 'test ah, 5',
            0x9159A4: 'jp 0x915a0a',
            0x915A00: 'call 0x916c70',
            0x915A05: 'jmp 0x915947',
            0x916CE3: 'sub edx, 1',
            0x916CE9: 'mov dword ptr [eax + 4], edx',
        },
    )
    reals(c, {0x9157F6: 10, 0x915999: 0, 0x915A42: 2})
    witnesses(
        c,
        {
            838332: '70',
            814030: '+ 280',
            813811: '+ 236',
            813815: 'v47[34]',
            165254: '372) = a4',
            333503: '5816C0',
            282172: '913E60',
            280916: '44)',
            161481: '303)',
            695510: '2116',
            695522: '2088',
            695551: '1272',
            695553: '476) = 3',
            695554: '140',
            695593: 'B3AE20',
            695621: '916BE0',
            695633: '- a2',
            695643: '>= 0.0',
            695647: '916C70',
            695651: '530',
            695652: '> 2.0',
            695653: '916950',
            696486: '2117',
            696490: '2120',
            696576: '916D40',
            696625: '916E10',
            696647: 'a3[4]',
            696662: '28 *',
            959982: '0x18',
            960002: '12)',
            163745: '-1',
            163747: '160',
            163756: '1341',
            163767: '916950',
            702686: '9251F0',
            702687: '9163B0',
        },
    )


def report(c, record, check):
    verify(c)
    for obj, write, offset, from_, use in (
        ('L', 0xA0C7ED, 136, 'H+280', 0xA0C7D9),
        ('C', 0x483E97, 1488, '[L+136]', 0xA0BF90),
        ('C', 0x483EA3, 1492, 'L+140', 0xA0BF90),
        ('M', 0x581D94, 176, 'V', 0x581D61),
        ('V', 0x913EDB, 1820, 'H+280', 0x581DCC),
        ('D', 0x92521C, 6872, '[M+176]', 0x925214),
        ('V', 0x915BBD, 1812, 'D', 0x92523B),
    ):
        record('pick-pointers', obj, hx(write), offset, from_, hx(use))
    for state, mode, linked, (curve, hit) in product(
        (1, 2, 3, 4), range(4), range(2), ((0, 0), (1, 0), (1, 1))
    ):
        for reached in (0, 1) if state != 2 and mode == 1 else (None,):
            p = source(state, mode, linked, curve=curve, ok=hit, reached=reached)
            record(
                'pick-view',
                state,
                mode,
                linked,
                curve,
                hit,
                reached,
                p.source,
                hx(p.via),
                p.mode,
                int(p.capture),
            )
    rows = table(
        'V 讀的球狀態',
        'J 旗',
        '先後',
        '先指誰',
        '入 +1904',
        '本次來源',
        '列中 D',
        '末指誰',
        '末 +1904',
        '再一次 V',
    )
    for state, flag, first in product((1, 2), range(2), range(2)):
        actor, before, choice, end, after, nxt = order(state, flag, first)
        head = (state, flag, 'D→V' if first else 'V→D', actor, before, choice.source)
        tail = (actor if choice.capture else 0, end, after, nxt.source)
        record('pick-relink', *head, hx(choice.via), *tail)
        rows.append(row(*head, *tail))
    for f, e, h, raw, b, high in product((0, 16, 128), range(2), range(2), range(2), range(2), range(2)):
        if not h and raw:
            continue
        flag, pc = mark(e, h, raw, b, high)
        record('pick-mark', f, e, h, raw if h else None, b, high, flag, {0: 5, 16: 60}.get(f, 52), -1, hx(pc))
    for dt in (0.125, 0.5, 2.0):
        armed, time, history = True, 0.0, ()
        for i in range(1, 2 + int(10 / dt)):
            before = (int(armed), compact(time))
            armed, time, history, clear, removed = retain(armed, time, history, dt)
            record(
                'pick-retain',
                dt,
                i,
                *before,
                int(armed),
                compact(time),
                int(clear),
                len(history),
                compact(history[0]),
                removed,
            )
    document(
        'view',
        'V 還指著 7，這一輪卻從 B 取位置',
        [
            [
                '## L、C 和 V 在哪裡取得同一個 B',
                '',
                '只在下面各次取到**相同的 Host H**、系統與表相符、指標沒有再換時，才能把 B.v23 的結果接到繪圖球 V。`pick-pointers` 的方括號表示間接取值。',
                '',
                '1. `A44FCF → 47F9D0` 在 **H+280** 建[邏輯球 B](clocks.md)。Game.v1 `A0C7C6` 取資源表 v10(0)，`A0C7ED` 把 H+280 放入 **L+136**。',
                '2. Game.v13 `A0BF90` 呼 P+40 的 C.v59，`483E97` 將第三實參寫入 **C+1488**。第四實參是 L+140，寫 C+1492；不要把[參數表](pick-finish.md)當球。',
                '3. [載入](opening-render.md) F≠64 的 `5E31DF` 同樣查 v10(0)，`5E322C` 同樣加 280。成功那支 `913EDB` 寫入 **V+1820**。M+176 指 V，V+1812 卻是另一個可改的[繪圖角色指標](pick-history.md)。',
            ],
            [
                '## V.v23 自己決定要不要用指回的 D',
                '',
                '限全域表確有 V、過[逐物件更新](step-frame.md)且 V+2116、+2088 皆零。前者非零另用 +1816；後者非零另讀 +2076 的列。普通路 +2060、+2064 各加 dt；若 +1916 有解，還會先取[段界事件](solutions.md)。以下從 `9154DF` 起。',
                '',
                '* **B+1272=2 優先**，完全不問 V+1812。寫 V+1904=3，`915521` 呼 B.v35 取 B+1212，`915535` 交 V.v18。若 `V+112 & 18h = 0`，`B483EE` 那支可見 V+12 的 XYZ 直接抄入。',
                '* 不是 2 且 V+1904=0，有 D 才 `91559F → B3AE20` 取 D 的 `BALL`。模式 1 另查內插（+2060 ≥ +2024 用 +2024，否則用 +2060），模式 2 另看 +1916 及 `5DE030`。模式 3 在這段**不交新位置**。`pick-view` 的 archive1812 是稍後寫入歷史列的條件，不是刪除 V 的原指標。',
                '',
                '例：原本 V+1812 指 7、模式 3，2 的 D 收一筆組 23 的 J。若旗為 1，D 會連 V 並清模式。假設兩者都各執行一次，沒有別的寫入或通知；再給同球狀態跑一次 V。列中 D=0 指空。',
                *rows,
                '',
                '上半可以比較[授球之後](pick-award.md)的兩種先後；下半只測狀態優先權，並非假定授球後仍一定為 2。**不是**用球員列舉次序猜全域表順序，也沒有把 V.v18 的輸入當作螢幕像素。',
            ],
            [
                '## 兩秒與十秒',
                '',
                '`480730` 有系統時給[介面命令 10](passing-hud.md)一個 −1。再取到 V 且 B+1348=0 時，B+1304 空，或有解但 `5DED00` 回零或 B+1341 非零，才 `916950(1)`：V+2117=1、+2120=0。這不是清 +1812 或 +1904。`pick-mark` 也分列另寫的 B+1344。',
                '',
                '普通尾 `915889 → 916BE0` 把 **10、V 的 XYZ、D 或空** 追加到 V+2076。每節點 28 B，前 8 B 是鏈；所有節點含新增的先減 dt，再從頭移除時間小於零者。另有 `915A10` 只在 +2117 開時累 +2120，**大於 2** 才呼 `916950(0)`，這一呼不把 +2120 歸零。',
                '',
                '`pick-retain` 從空列和 `916950(1)` 後起算，沒有中斷或再開。dt=.125 時第 16 次仍開，第 17 次清旗；首筆第 80 次恰為零仍在，第 81 次才移除。這兩個時間都不是 Host 鎖，也不是 B 的 +1328。',
            ],
        ],
        check,
    )
