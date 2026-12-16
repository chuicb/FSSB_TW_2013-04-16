"""The order of the no.3 and no.4 guards matters. Do not interpret the returned byte as an award bit."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import sites, string
from passing_probe import CHAR, hx, slots
from steal_probe import APPLY, document

TABLES = {
    'steal-apply': 'no value origin secondParity action self target clearSelf clearBall face targetVA selfVA role2 queue award clockK2',
    'steal-pairs': 'no value actor before saved next new1496 new1508 new1500 new1509 new1524 new1528',
    'steal-zero': 'before F39rem value after target historyFlag award queue',
}
# Local proposals plus reductions to zero and the two direct interruptions. Not a decoder for arbitrary data.
KNOWN = {1: range(5), 3: (0, 1), 4: (0,), 6: range(5), 9: (0, 5, 6, 7)}


class Action(NamedTuple):
    name: str
    no: int
    other: int | None
    face: str | None
    other_site: int | None
    site: int
    queue: int | None = None

    @property
    def early(self):
        return self.no in (3, 9)

    @property
    def strips(self):
        return self.other is not None and self.queue != 1 and self.no != 3


def again(no, value):
    return no not in (3, 4) and not value


def action(no, value, parity=None):
    require(no in KNOWN and value in KNOWN[no], 'scope of responses')
    require(parity is None or again(no, value) and parity in (0, 1), 'repeat F39 only on miss')
    if no == 3:
        return Action('延取', 3, 2, 'R.v35', 0x51EA9D, 0x51EAAA)
    if no == 4:
        return Action('中斷', 5, None, None, None, 0x51EB11)
    if value == 1:
        return Action('取', no, 1, 'R.BALL', 0x51EC4C, 0x51ED10, 1)
    if value in range(2, 8):
        if no == 9:
            return Action('延撥', 9, 3, 'V+12', 0x51F199, 0x51F37B)
        return Action('撥', no, 1, 'V+12', 0x51F1BC, 0x51F37B, 2)
    return Action('未中', 6 if parity else 2, None, None, None, 0x51F529)


def pairs(a, other, now, prev, pending):
    """Three pairs after direct stores, before a possible 4D6650. C+1508 deliberately NOT C+1509."""
    if other and not a.other:
        return prev, now, pending
    return ((now[0], prev[1]), (22, a.other) if other else (21, a.no), (0, 0) if a.other else pending)


def verify(c):
    slots(c, CHAR, {35: 0x47C800, 40: 0x47CCC0})
    require(string(c, 0x51EB82) == 'BALL', 'aim node')
    require(sites(c, APPLY, 0x49E670) == (0x51EAAA, 0x51EB11, 0x51ED10, 0x51F37B, 0x51F529), 'five histories')
    require(sites(c, APPLY, 0x51F750) == (0x51EA9D, 0x51EC4C, 0x51F199, 0x51F1BC), 'four target histories')
    instructions(
        c,
        {
            0x51E8E9: 'mov ecx, dword ptr [ebp + 0x10]',
            0x51E8F0: 'call 0x57b2b0',
            0x51E8FE: 'mov eax, dword ptr [ebp + 0x14]',
            0x51E901: 'mov dword ptr [edx + 0x6d8], eax',
            0x51E90D: 'mov edx, dword ptr [ebp + 0x10]',
            0x51E910: 'mov dword ptr [ecx + 0x590], edx',
            0x51E91C: 'add eax, 0x4bc',
            0x51E921: 'mov ecx, dword ptr [ebp + 0x18]',
            0x51E924: 'mov dword ptr [eax], ecx',
            0x51E926: 'mov edx, dword ptr [ebp + 0x1c]',
            0x51E929: 'mov dword ptr [eax + 4], edx',
            0x51E92C: 'mov ecx, dword ptr [ebp + 0x20]',
            0x51E92F: 'mov dword ptr [eax + 8], ecx',
            0x51E983: 'cmp eax, 3',
            0x51E986: 'jne 0x51eab4',
            0x51E99A: 'fstp dword ptr [edx + 0x534]',
            0x51E9AC: 'mov byte ptr [ecx + 0x538], 0',
            0x51E9B3: 'push 0',
            0x51E9B5: 'push 0',
            0x51E9BD: 'call 0x52d1a0',
            0x52D1AD: 'mov dword ptr [eax + 0x5f4], ecx',
            0x52D1B9: 'mov byte ptr [edx + 0x5f8], al',
            0x51E9CE: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x51E9D4: 'mov dword ptr [edx + 0x5d8], ecx',
            0x51E9E6: 'mov cl, byte ptr [eax + 0x5e4]',
            0x51E9EC: 'mov byte ptr [edx + 0x5e4], cl',
            0x51E9FB: 'mov dword ptr [edx + 0x5dc], eax',
            0x51EA0A: 'mov byte ptr [ecx + 0x5e5], dl',
            0x51EA10: 'mov dword ptr [0x11b604c], 0',
            0x51EA2C: 'mov eax, dword ptr [edx + 0x8c]',
            0x51EA40: 'fld dword ptr [edx + 0x428]',
            0x51EA46: 'fstp dword ptr [ecx + 0x42c]',
            0x51EA70: 'mov edx, dword ptr [eax + 0xa0]',
            0x51EA7E: 'fstp dword ptr [eax + 0x428]',
            0x51EA8A: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x51EA90: 'mov eax, dword ptr [edx]',
            0x51EA92: 'push eax',
            0x51EA93: 'push 2',
            0x51EA95: 'push 0x16',
            0x51EA97: 'mov ecx, dword ptr [ebp - 0x14]',
            0x51EA9A: 'mov ecx, dword ptr [ecx + 0x28]',
            0x51EA9D: 'call 0x51f750',
            0x51EAAA: 'call 0x49e670',
            0x51EAAF: 'jmp 0x51f52e',
            0x51EAB8: 'cmp edx, 4',
            0x51EABB: 'jne 0x51eb1b',
            0x51EAC9: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x51EACF: 'mov dword ptr [eax + 0x5d8], edx',
            0x51EAE1: 'mov dl, byte ptr [ecx + 0x5e4]',
            0x51EAE7: 'mov byte ptr [eax + 0x5e4], dl',
            0x51EAF6: 'mov dword ptr [eax + 0x5dc], ecx',
            0x51EB02: 'mov byte ptr [edx + 0x5e5], 5',
            0x51EB11: 'call 0x49e670',
            0x51EB16: 'jmp 0x51f52e',
            0x51EB1B: 'cmp dword ptr [ebp + 0x14], 1',
            0x51EB1F: 'jne 0x51eeee',
            0x51EB25: 'push 0',
            0x51EB27: 'push 0',
            0x51EB2F: 'call 0x52d1a0',
            0x51EB40: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x51EB46: 'mov dword ptr [eax + 0x5d8], edx',
            0x51EB58: 'mov dl, byte ptr [ecx + 0x5e4]',
            0x51EB5E: 'mov byte ptr [eax + 0x5e4], dl',
            0x51EB6D: 'mov dword ptr [eax + 0x5dc], ecx',
            0x51EB7C: 'mov byte ptr [edx + 0x5e5], al',
            0x51EB82: 'push 0x107ecd0',
            0x51EB8D: 'call 0xb323e0',
            0x51EBC1: 'call 0xb3ae20',
            0x51EBF3: 'fld dword ptr [edx + 0x428]',
            0x51EBF9: 'fstp dword ptr [ecx + 0x42c]',
            0x51EC2C: 'mov edx, dword ptr [eax + 0xa0]',
            0x51EC3A: 'fstp dword ptr [eax + 0x428]',
            0x51EC40: 'push 0',
            0x51EC42: 'push 1',
            0x51EC44: 'push 0x16',
            0x51EC4C: 'call 0x51f750',
            0x51ED10: 'call 0x49e670',
            0x51EE02: 'call 0x52d4a0',
            0x51EE0D: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x51EE1A: 'call 0x4d6650',
            0x51EE81: 'push 3',
            0x51EE8B: 'mov edx, dword ptr [eax + 0xa0]',
            0x51EEBE: 'mov edx, dword ptr [ecx + 0x1298]',
            0x51EECA: 'cmp dword ptr [ebp - 0x211c], 2',
            0x51EED1: 'jne 0x51eedf',
            0x51EED3: 'mov dword ptr [0x1188620], 0x18',
            0x51EEDF: 'mov dword ptr [0x1188620], 0x14',
            0x51EEE9: 'jmp 0x51f52e',
            0x51EEEE: 'cmp dword ptr [ebp + 0x14], 2',
            0x51EEF2: 'je 0x51ef16',
            0x51EEF4: 'cmp dword ptr [ebp + 0x14], 3',
            0x51EEF8: 'je 0x51ef16',
            0x51EEFA: 'cmp dword ptr [ebp + 0x14], 4',
            0x51EEFE: 'je 0x51ef16',
            0x51EF00: 'cmp dword ptr [ebp + 0x14], 5',
            0x51EF04: 'je 0x51ef16',
            0x51EF06: 'cmp dword ptr [ebp + 0x14], 6',
            0x51EF0A: 'je 0x51ef16',
            0x51EF0C: 'cmp dword ptr [ebp + 0x14], 7',
            0x51EF10: 'jne 0x51f477',
            0x51EFE0: 'push 0',
            0x51EFE2: 'push 0',
            0x51EFEA: 'call 0x52d1a0',
            0x51EFFB: 'mov eax, dword ptr [edx + 0x5dc]',
            0x51F001: 'mov dword ptr [ecx + 0x5d8], eax',
            0x51F013: 'mov al, byte ptr [edx + 0x5e4]',
            0x51F019: 'mov byte ptr [ecx + 0x5e4], al',
            0x51F028: 'mov dword ptr [ecx + 0x5dc], edx',
            0x51F037: 'mov byte ptr [eax + 0x5e5], cl',
            0x51F05E: 'call 0x57f3b0',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x51F06F: 'add eax, 0xc',
            0x51F098: 'fld dword ptr [edx + 0x428]',
            0x51F09E: 'fstp dword ptr [ecx + 0x42c]',
            0x51F0D1: 'mov edx, dword ptr [eax + 0xa0]',
            0x51F0DF: 'fstp dword ptr [eax + 0x428]',
            0x51F161: 'cmp ecx, 9',
            0x51F164: 'jne 0x51f1b0',
            0x51F174: 'fstp dword ptr [eax + 0x534]',
            0x51F186: 'mov byte ptr [edx + 0x538], 0',
            0x51F18D: 'push 0',
            0x51F18F: 'push 3',
            0x51F191: 'push 0x16',
            0x51F199: 'call 0x51f750',
            0x51F19E: 'push 2',
            0x51F1A6: 'call 0x53a4a0',
            0x51F1AB: 'jmp 0x51f373',
            0x51F1B0: 'push 0',
            0x51F1B2: 'push 1',
            0x51F1B4: 'push 0x16',
            0x51F1BC: 'call 0x51f750',
            0x51F1C1: 'push 2',
            0x51F1C9: 'call 0x53a4a0',
            0x51F1CE: 'push 2',
            0x51F1DC: 'call 0x480650',
            0x53A4A7: 'cmp dword ptr [0x11b68a4], 0',
            0x53A4AE: 'je 0x53a4bd',
            0x53A4B3: 'mov dword ptr [eax + 0x77c], 0xffffffff',
            0x53A4C0: 'mov edx, dword ptr [ebp + 8]',
            0x53A4C3: 'mov dword ptr [ecx + 0x5a4], edx',
            0x51F37B: 'call 0x49e670',
            0x51F3EB: 'mov edx, dword ptr [ecx + 0x590]',
            0x51F3F8: 'call 0x57b2b0',
            0x51F41E: 'mov eax, dword ptr [edx + 0x8c]',
            0x51F440: 'fld1',
            0x51F44E: 'add ecx, 0x4bc',
            0x51F462: 'call 0x477f30',
            0x51F46D: 'call 0x487d60',
            0x51F472: 'jmp 0x51f52e',
            0x51F483: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x51F489: 'mov dword ptr [eax + 0x5d8], edx',
            0x51F49B: 'mov dl, byte ptr [ecx + 0x5e4]',
            0x51F4A1: 'mov byte ptr [eax + 0x5e4], dl',
            0x51F4B0: 'mov dword ptr [eax + 0x5dc], ecx',
            0x51F4F3: 'mov byte ptr [edx + 0x5e5], 2',
            0x51F50B: 'mov byte ptr [eax + 0x5e5], 6',
            0x51F51A: 'mov byte ptr [ecx + 0x5e5], 2',
            0x51F529: 'call 0x49e670',
        },
    )
    instructions(
        c,
        {
            0x51F75F: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x51F765: 'mov dword ptr [eax + 0x5d8], edx',
            0x51F771: 'mov dl, byte ptr [ecx + 0x5e4]',
            0x51F777: 'mov byte ptr [eax + 0x5e4], dl',
            0x51F783: 'mov dword ptr [eax + 0x5dc], ecx',
            0x51F78F: 'mov byte ptr [edx + 0x5e5], al',
            0x51F798: 'mov dword ptr [ecx + 0x5f4], 0',
            0x51F7A5: 'mov byte ptr [edx + 0x5f8], 0',
            0x51F7B1: 'fstp dword ptr [eax + 0x74c]',
            0x51F7BA: 'mov byte ptr [ecx + 0x6fd], 0',
            0x51F7E1: 'cmp ecx, 2',
            0x51F7E4: 'jne 0x51f872',
            0x51F80D: 'call 0x57b2b0',
            0x51F829: 'mov eax, dword ptr [edx + 0x8c]',
            0x51F837: 'fld dword ptr [edx + 0x428]',
            0x51F83D: 'fstp dword ptr [ecx + 0x42c]',
            0x51F861: 'mov edx, dword ptr [eax + 0xa0]',
            0x51F86C: 'fstp dword ptr [eax + 0x428]',
            0x51F8EB: 'call 0x49e7a0',
        },
    )
    witnesses(
        c,
        {
            232140: 'v57 = sub_57B2B0(v58, a4);',
            232141: '*(_DWORD *)(this + 1752) = a5;',
            232142: '*(_DWORD *)(this + 1424) = a4;',
            232143: '*(_DWORD *)(this + 1212) = a6;',
            232144: '*(_DWORD *)(this + 1216) = a7;',
            232145: '*(_DWORD *)(this + 1220) = a8;',
            232149: 'if ( a3 == 3 )',
            232151: '*(float *)(*(_DWORD *)(this + 1488) + 1332) = 0.0;',
            232152: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1336) = 0;',
            232153: 'sub_52D1A0(this, 0, 0);',
            232155: '*(_BYTE *)(this + 1508) = *(_BYTE *)(this + 1508);',
            232158: 'dword_11B604C = 0;',
            232166: 'sub_51F750(*(_DWORD **)(v57 + 40), 22, 2, **(_DWORD **)(this + 1256));',
            232167: 'LOBYTE(v8) = sub_49E670((float *)this, 0);',
            232169: 'else if ( a3 == 4 )',
            232174: '*(_BYTE *)(this + 1509) = 5;',
            232177: 'else if ( a5 == 1 )',
            232184: 'v20 = sub_B323E0(&v33, "BALL");',
            232197: 'sub_51F750(*(_DWORD **)(v57 + 40), 22, 1, 0);',
            232215: 'sub_49E670((float *)this, 0);',
            232237: 'sub_52D4A0(this, *(_DWORD *)(this + 1500));',
            232238: 'sub_4D6650(this, *(_DWORD **)(this + 1256));',
            232246: 'dword_1188620 = 24;',
            232248: 'dword_1188620 = 20;',
            232250: 'else if ( a5 == 2 || a5 == 3 || a5 == 4 || a5 == 5 || a5 == 6 || a5 == 7 )',
            232269: 'sub_52D1A0(this, 0, 0);',
            232275: ':details::SchedulerBase::GetAnonymousScheduleGroup(v13) + 12);',
            232300: 'if ( a3 == 9 )',
            232304: 'sub_51F750(*(_DWORD **)(v57 + 40), 22, 3, 0);',
            232305: 'sub_53A4A0(*(_DWORD **)(v57 + 40), 2);',
            232309: 'sub_51F750(*(_DWORD **)(v57 + 40), 22, 1, 0);',
            232310: 'sub_53A4A0(*(_DWORD **)(v57 + 40), 2);',
            232311: 'sub_480650(*(int **)(this + 1488), 2);',
            232351: 'sub_49E670((float *)this, 0);',
            232355: 'v40 = sub_57B2B0(v42, *(_DWORD *)(this + 1424));',
            232360: 'v38 = 1.0;',
            232362: 'LOBYTE(v8) = sub_487D60(v41);',
            232367: '*(_BYTE *)(this + 1508) = *(_BYTE *)(this + 1508);',
            232371: 'v34 = sub_AEAA00() % 2;',
            232375: '*(_BYTE *)(this + 1509) = 6;',
            232379: '*(_BYTE *)(this + 1509) = 2;',
            232384: '*(_BYTE *)(this + 1509) = 2;',
            232386: 'LOBYTE(v8) = sub_49E670((float *)this, 0);',
            232479: '*(this + 374) = *(this + 375);',
            232480: '*((_BYTE *)this + 1508) = *((_BYTE *)this + 1508);',
            232481: '*(this + 375) = a2;',
            232482: '*((_BYTE *)this + 1509) = a3;',
            232483: '*(this + 381) = 0;',
            232484: '*((_BYTE *)this + 1528) = 0;',
            232485: '*((float *)this + 467) = 0.0;',
            232486: '*((_BYTE *)this + 1789) = 0;',
            232488: 'if ( a3 == 2 )',
            232491: 'v8 = sub_57B2B0(v9, a4);',
            232506: 'return sub_49E7A0(this, 0);',
            238414: '*(_DWORD *)(this + 1524) = a2;',
            238415: '*(_BYTE *)(this + 1528) = a3;',
            244600: '*(this + 479) = -1;',
            244602: '*(this + 361) = a2;',
            280916: 'return *((struct Concurrency::details::ScheduleGroupBase **)this + 44);',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('交號', '回值', '路', '自己', '對方', '此刻排 B', '自己歷史呼址')
    for no, values in KNOWN.items():
        for v in values:
            for p in (None, 0, 1) if again(no, v) else (None,):
                a = action(no, v, p)
                record(
                    'steal-apply',
                    no,
                    v,
                    '直呼' if no == 4 else 'Q',
                    p,
                    a.name,
                    a.no,
                    a.other,
                    int(a.other is not None),
                    int(a.early),
                    a.face,
                    hx(a.other_site),
                    hx(a.site),
                    int(a.strips),
                    a.queue,
                    int(a.queue == 1),
                    24 if a.queue == 1 else None,
                )
                if p is not None:
                    continue
                rows.append(
                    row(
                        no,
                        v,
                        a.name,
                        f'21:{a.no}',
                        f'22:{a.other}' if a.other else '—',
                        a.queue or '—',
                        hx(a.site),
                    )
                )
                for other, local in product((False, True), (False, True)):
                    if local and other:
                        continue
                    before, old, pending = (
                        ((1, 6), (23, 1), (2, 4))
                        if other
                        else ((21, 19) if local else (1, 19), (2, 25), (1, 10))
                    )
                    after = pairs(a, other, before, old, pending)
                    record(
                        'steal-pairs',
                        no,
                        v,
                        'R' if other else 'C已暫寫' if local else 'C未暫寫',
                        *(f'{x}:{y}' for x, y in (before, old, pending)),
                        *(x for pair in after for x in pair),
                    )
    for no, p in product((1, 6, 9), (None, 0, 1)):
        a = action(no, 0, p)
        record('steal-zero', no, '關' if p is None else p, 0, a.no, a.other, 0, 0, a.queue)
    document(
        'apply',
        '51E890 先看號，還是先看結果？',
        [
            [
                '## 最容易看錯的是 3 和 9',
                '',
                '先按第四欄查 R，把第五欄寫 C+1752，第四欄寫 +1424，位置寫 +1212 三分量。**號 3、4 在第五值判斷前**。下表限[提案](steal-calls.md)、[Host](steal-host.md)可能歸零及[兩次直呼](steal-pop.md)。假定要用的物件有效，F39 重選關。',
                *rows,
                '',
                '* 同為第五值 0，號 9 落「未中」，號 3 仍留 21:3、交 22:2。`steal-zero` 和 `steal-apply` 將[第二次 F39](steal-calls.md)單列：未中若 P+775 開，**再取**餘 0 變 2、餘 1 變 6；關也變 2。號 4 直改 5，不重選。',
                '* 只有「取」現在就 `51EE1A → 4D6650`，另按 K 寫 24/20。普通「撥」排 2，見[起點與初速](steal-drop.md)。兩個「延」先清 B+1332/+1336，等 [StealIn](steal-event.md) 再看當時的組號。不要把第五欄當布林。',
            ],
            [
                '## 一次重播會用哪對碼',
                '',
                '* C+1496 存套用前的組，+1508 是**原位讀回寫**，不是取當前 +1509；對方 `51F750` 亦同。`steal-pairs` 假設原號 19、舊號 25，有無已暫寫組 21 分列。拿到的是上一個組和更早的號，並不保證配成真實動作。',
                '* 有 22 才有這三處 `52D1A0(0,0)` 清自己的 +1524/+1528，R 進 `51F750` 也清兩格及 +1868/+1789。只看這些直接寫點，不混入後續授球或片尾。R 僅號 2 另查傳來的自己鍵轉向 C。',
                '* C 轉向點分三種：號 3 用 R.v35；立即取用 R 的 `BALL`；撥和延撥用 `57F3B0` 取到的 V+12。`51F46D` 又算單位向量，未見將這個暫存當初速交球。通知與計次另見[旁支](steal-effects.md)。',
            ],
        ],
        check,
    )
