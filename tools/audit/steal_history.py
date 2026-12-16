"""Two 64-byte histories. For 21, the seemingly hard-coded 1 passed to v78 is not the rate v11 uses."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from passing_probe import CHAR, hx, indexed, slots
from passing_records import stores
from steal_probe import document, number
from step_probe import reals
from step_render import D

TABLES = {
    'steal-history': 'group fn base J D width from loadVA storeVA',
    'steal-play': 'group fn v78 Cselect Cplay appendVA handler Dselect Dplay slotC slotD speedC speedD blendC blendD',
    'steal-rate': 'group P80 P428 C1752 C1544 J20 J52 D6896 D6928 toV78 playC playD',
}
# Maker, local, first copy, stop, v78 call, v78 arm, selector, v11 call, enqueue, v23 arm, handler, selector
PLAY = {
    21: (
        0x49E670,
        0x54,
        0x49E6E5,
        0x49E726,
        0x49E774,
        0x536000,
        0x536012,
        0x5360A6,
        0x49E783,
        0x919B9C,
        0x922460,
        0x92249B,
    ),
    22: (
        0x49E7A0,
        0x4C,
        0x49E7DA,
        0x49E80F,
        0x49E841,
        0x535063,
        0x535072,
        0x5350F9,
        0x49E850,
        0x919BBC,
        0x922550,
        0x9225A7,
    ),
}


def speed(group, p80, p428=0):
    require(group in PLAY, 'group 21/22')
    return single(p80 * single(0.007) + single(0.67) + single(p428)) if group == 21 else 1.0


def flagged(group, value):
    return int(group == 21 and value == 1)


def verify(c):
    slots(c, CHAR, {78: 0x534ED0, 11: 0xB40680})
    slots(c, D, {23: 0x919710, 25: 0x91B7D0, 11: 0xB40680})
    instructions(
        c,
        {
            0x49B6BC: 'mov dword ptr [eax + 0x14], 0',
            0x49B6C6: 'fld1',
            0x49B6C8: 'fstp dword ptr [ecx + 0x34]',
            0x49B6CE: 'fld dword ptr [0x1079ee4]',
            0x49B6D4: 'fstp dword ptr [edx + 0x38]',
            0x49E6A0: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x49E6A6: 'fld dword ptr [ecx + 0x1ac]',
            0x49E6AC: 'fstp dword ptr [ebp - 0x10]',
            0x49E6AF: 'mov edx, dword ptr [ebp - 0x78]',
            0x49E6B2: 'mov eax, dword ptr [edx + 0x4e8]',
            0x49E6B8: 'fild dword ptr [eax + 0x50]',
            0x49E6BB: 'fmul qword ptr [0x107e628]',
            0x49E6C1: 'fadd qword ptr [0x107e620]',
            0x49E6C7: 'fadd dword ptr [ebp - 0x10]',
            0x49E6CA: 'mov ecx, dword ptr [ebp - 0x78]',
            0x49E6CD: 'fstp dword ptr [ecx + 0x608]',
            0x49E6D3: 'lea ecx, [ebp - 0x54]',
            0x49E6D6: 'call 0x49b630',
            0x49E726: 'cmp dword ptr [edx + 0x6d8], 1',
            0x49E72D: 'jne 0x49e738',
            0x49E72F: 'mov dword ptr [ebp - 0x40], 1',
            0x49E736: 'jmp 0x49e73f',
            0x49E738: 'mov dword ptr [ebp - 0x40], 0',
            0x49E73F: 'push 0',
            0x49E742: 'fld dword ptr [0x1079ee4]',
            0x49E74C: 'fld1',
            0x49E754: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x49E75F: 'mov eax, dword ptr [edx + 0x5dc]',
            0x49E76E: 'mov eax, dword ptr [edx + 0x138]',
            0x49E774: 'call eax',
            0x49E776: 'lea ecx, [ebp - 0x54]',
            0x49E77D: 'add ecx, 0x4d0',
            0x49E783: 'call 0x5493e0',
            0x49E7C8: 'lea ecx, [ebp - 0x4c]',
            0x49E7CB: 'call 0x49b630',
            0x49E80C: 'push 0',
            0x49E80F: 'fld dword ptr [0x1079ee4]',
            0x49E819: 'fld1',
            0x49E821: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x49E82C: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x49E83B: 'mov eax, dword ptr [edx + 0x138]',
            0x49E841: 'call eax',
            0x49E843: 'lea ecx, [ebp - 0x4c]',
            0x49E84A: 'add ecx, 0x4d0',
            0x49E850: 'call 0x5493e0',
            0x534F49: 'mov ecx, dword ptr [ebp + 8]',
            0x534F58: 'sub edx, 1',
            0x534F61: 'cmp dword ptr [ebp - 0xad8], 0x36',
            0x534F68: 'ja 0x539e73',
            0x534F74: 'movzx ecx, byte ptr [eax + 0x539edc]',
            0x534F7B: 'jmp dword ptr [ecx*4 + 0x539e94]',
            0x536000: 'push 0',
            0x536002: 'movzx eax, byte ptr [ebp + 0xc]',
            0x536007: 'mov ecx, dword ptr [ebp + 8]',
            0x536012: 'call 0x43e550',
            0x53603A: 'call 0xb323e0',
            0x536056: 'fldz',
            0x53605C: 'fldz',
            0x536061: 'push 0',
            0x536064: 'fld dword ptr [0x1079ee4]',
            0x536074: 'fld dword ptr [eax + 0x608]',
            0x53607A: 'fstp dword ptr [esp]',
            0x53608C: 'mov ecx, dword ptr [eax + 0x600]',
            0x536093: 'push 0',
            0x5360A3: 'mov edx, dword ptr [eax + 0x2c]',
            0x5360A6: 'call edx',
            0x535063: 'push 0',
            0x535065: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x53506A: 'mov edx, dword ptr [ebp + 8]',
            0x535072: 'call 0x43e550',
            0x535097: 'call 0xb323e0',
            0x5350B3: 'fldz',
            0x5350B9: 'fldz',
            0x5350BE: 'push 0',
            0x5350C1: 'fld dword ptr [0x1079ee4]',
            0x5350CB: 'fld1',
            0x5350DF: 'mov ecx, dword ptr [eax + 0x600]',
            0x5350E6: 'push 0',
            0x5350F6: 'mov edx, dword ptr [eax + 0x2c]',
            0x5350F9: 'call edx',
            0x5494CB: 'call 0x54b9d0',
            0x5494E5: 'mov dword ptr [ecx + 0x10], eax',
            0x54B9ED: 'mov ecx, 0x10',
            0x54B9F5: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x9198AE: 'call 0xb8ff30',
            0x9198B9: 'mov eax, dword ptr [edx + 0x1ad4]',
            0x9198BF: 'add eax, 0x4d0',
            0x91999E: 'cmp dword ptr [eax + 0x10], 0',
            0x9199AA: 'jne 0x919f98',
            0x9199DE: 'call 0x927450',
            0x9199F5: 'add edi, 0x1adc',
            0x9199FB: 'mov ecx, 0x10',
            0x919A00: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x919A40: 'mov eax, dword ptr [edx + 0x1ae0]',
            0x919A52: 'sub ecx, 1',
            0x919A5B: 'cmp dword ptr [ebp - 0x440], 0x36',
            0x919A62: 'ja 0x919f8b',
            0x919A6E: 'jmp dword ptr [edx*4 + 0x91ac30]',
            0x919BA2: 'call 0x922460',
            0x919BAD: 'mov dword ptr [ecx + 0x1b94], 0xffffffff',
            0x919BB7: 'jmp 0x919f8b',
            0x919BC2: 'call 0x922550',
            0x919BCD: 'mov dword ptr [edx + 0x1b94], 0xffffffff',
            0x919BD7: 'jmp 0x919f8b',
            0x919F8E: 'call 0x9271f0',
            0x919F93: 'jmp 0x919999',
            0x922488: 'push 0',
            0x92248D: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x922495: 'push 0x15',
            0x92249B: 'call 0x43e550',
            0x9224CD: 'fld dword ptr [eax + 0x1b10]',
            0x9224DF: 'call 0x926870',
            0x922594: 'push 0',
            0x922599: 'movzx eax, byte ptr [edx + 0x1ae9]',
            0x9225A1: 'push 0x16',
            0x9225A7: 'call 0x43e550',
            0x9225D6: 'fld1',
            0x9225E4: 'call 0x926870',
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
    reals(
        c,
        {
            0x49B6CE: 0.1,
            0x49E6BB: single(0.007),
            0x49E6C1: single(0.67),
            0x49E742: 0.1,
            0x49E80F: 0.1,
            0x5350C1: 0.1,
            0x536064: 0.1,
        },
    )
    witnesses(
        c,
        {
            174478: '*(this + 5) = 0;',
            174479: '*((float *)this + 13) = 1.0;',
            174480: '*((float *)this + 14) = 0.1f;',
            175584: 'v10 = *(float *)(*((_DWORD *)this + 314) + 428);',
            175585: ' 314) + 80) * 0.007000000216066837 + 0.6700000166893005 + v10;',
            175588: '*(float *)v4 = *(this + 374);',
            175591: 'v6 = *((_BYTE *)this + 1509);',
            175592: 'v8 = 0.0;',
            175593: 'v9 = *(this + 386);',
            175594: 'v7 = *((_DWORD *)this + 438) == 1;',
            175601: 'return sub_5493E0((_DWORD *)this + 308, v4);',
            175615: 'v4[0] = *(this + 374);',
            175618: 'v6 = *((_BYTE *)this + 1509);',
            175619: 'v7 = 0.0;',
            175626: 'return sub_5493E0(this + 308, v4);',
            242988: 'case 22:',
            243000: 'sub_43E550(v469, a2, a3, nullptr);',
            243009: '1.0,',
            243010: '0.1f,',
            244130: 'case 21:',
            244132: 'sub_43E550(v450, a2, a3, nullptr);',
            244141: '*((float *)this + 386),',
            244142: '0.1f,',
            698123: 'GDynamicActor::sub_B8FF30(this, a2);',
            698124: 'v84 = (_DWORD *)(*(_DWORD *)(this + 6868) + 1232);',
            698147: 'qmemcpy((void *)(this + 6876), v37, 64);',
            702626: 'sub_43E550(v5, 21, *(unsigned __int8 *)(this + 6889), nullptr);',
            702630: 'sub_926870(this, *v2, *(float *)(this + 6928));',
            702653: 'sub_43E550(v5, 22, *(unsigned __int8 *)(this + 6889), nullptr);',
            702657: 'sub_926870(this, *v2, 1.0);',
            704510: ')(this + 1820), a2, a3, *(float *)(this + 6956), 0, 0.0, 0.0);',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('組', 'J+', 'D+', '寬', '來源', '讀位址', '寫位址')
    for g, (fn, base, start, stop, v78, arm, selector, call, put, darm, handler, dselector) in PLAY.items():
        require(
            indexed(c, 0x539E94, g - 1, 0x539EDC) == arm and indexed(c, 0x91AC30, g - 1) == darm,
            'C and D switch',
        )
        record(
            'steal-play',
            g,
            hx(fn),
            hx(v78),
            hx(selector),
            hx(call),
            hx(put),
            hx(handler),
            hx(dselector),
            '926936',
            1536,
            1820,
            'C1544' if g == 21 else 1,
            'D6928' if g == 21 else 1,
            0.1,
            'D6956',
        )
        direct = stores([x for x in c.asm(fn) if start <= x[0] < stop], base)
        expected = {0: 1496, 4: 1500, 12: 1508, 13: 1509, 48: None}
        if g == 21:
            expected[52] = 1544
        require({k: v[0] for k, v in direct.items()} == expected, 'J sources')
        for j, (origin, w, read, write) in direct.items():
            direct[j] = ('C' + str(origin) if origin else '零', w, read, write)
        direct[20] = ('C1752==1', 4, 0x49E726, 0x49E72F) if g == 21 else ('零', 4, None, 0x49B6BC)
        if g == 21:
            record('steal-history', g, hx(fn), -base, 20, 6896, 4, 'C1752!=1', hx(0x49E726), hx(0x49E738))
        else:
            direct[52] = ('一', 4, 0x49B6C6, 0x49B6C8)
        direct[56] = ('0.1f', 4, 0x49B6CE, 0x49B6D4)
        for j, (origin, w, read, write) in sorted(direct.items()):
            record('steal-history', g, hx(fn), -base, j, 6876 + j, w, origin, hx(read), hx(write))
            rows.append(row(g, j, 6876 + j, w, origin, hx(read) or '—', hx(write)))
    for g, s, u, v in product((21, 22), (0, 30, 50, 90), (-0.1, 0, 0.125), range(8)):
        r = number(speed(g, s, u))
        bit = flagged(g, v)
        record('steal-rate', g, s, u, v, r if g == 21 else None, bit, r, bit, r, 1, r, r)
    document(
        'history',
        'P+80 還管手伸得多快？',
        [
            [
                '## v78 取得 1，v11 卻未必',
                '',
                '* `49E670`：`C+1544=f(P+80 × .007f + .67f + P+428)`，先取 int 抄截值再用浮點運算；P+428 是[第三個加項](steal-adjust.md)，不是首關的 +420。例 50、0 得 **1.02**。',
                '* `49E774` 和 `49E841` 都交 1、.1、0 給 C.v78。可是組 21 查 `539EDC → 539E94` 走 `536000`，`536074` 另讀 **+1544** 給 `5360A6` 的 v11；組 22 走 `535063`，`5350CB` 的確是 1。都用 C+1536，過渡 .1f、非迴圈。`steal-rate` 給定參數，不推斷帳號數值。',
            ],
            [
                '## `49B630` 初始值與兩支覆寫',
                '',
                '選[動作](steal-clips.md)交給 C.v11 後才 `5493E0` 排 64 B 的 J 到 C+1232。列直接讀寫，21 J+20 表列的真支為 1，假支 `49E738` 置 0。組 22 留初始化的 0。',
                *rows,
                '',
                'D.v23 在推原段之後讀 J，複製到 D+6876。按 D+6880 走 `919BA2 / 919BC2`，分別用 **D+6928 / 1**；`926870 → 926936` 用 D+1820、D+6956 過渡，不讀 J+56。`D+6896` 是 `C+1752 == 1` 的一次快照，並非「取到了」或「正拿著球」。參見[重連](steal-view.md)。',
            ],
        ],
        check,
    )
