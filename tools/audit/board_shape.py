"""Get two literal keys from the first clip. These are inputs to C.v20, not matrices sampled by D."""

from itertools import product
from typing import NamedTuple

from board_probe import document
from board_relay import vectors
from client import instructions, require, row, table
from creation_ui import witnesses
from jumper_curve import show
from jumper_origin import UNIT
from opening_probe import string
from origins import checked_sample
from passing_probe import CHAR, hx, indexed, slots
from passing_timing import LISTS
from pick_sample import ratio
from steal_probe import distance, flat, number
from step_probe import reals
from step_spatial import fmt, vec

TABLES = {
    'board-axis': 'no switchVA axis originVA ballVA distanceVA setVA playVA',
    'board-track': 'no list copy clip query play event position key part track keys offset first xyz',
    'board-shape': 'no list short value center Q36 clip key axis horizontal dy xzDivisor yDivisor C1432 scale',
}
XZ = {1: 'Z', 3: 'Z', 5: 'X', 7: 'X', 9: 'X', 10: 'X', 11: 'X', 12: 'X', 13: 'Z', 14: 'Z'}
ARMS = {
    'Z': (0x538E0A, 0x538F1A, 0x538FE0, 0x53907F, 0x5391A2, 0x53921F),
    'X': (0x539250, 0x539361, 0x539427, 0x5394C5, 0x5395E8, 0x539665),
}


class Shape(NamedTuple):
    point: tuple | None = None  # C1432, not C1612
    gap: float | None = None
    high: float | None = None
    width: float | None = None
    height: float | None = None
    scale: tuple = UNIT


def shape(no, value, center, target, s):
    if not value or no not in XZ:
        return Shape()
    require(s is not None and s.ball is not None and target is not None, 'known successful target')
    x = XZ[no] == 'X'
    axis = 0 if x else 2
    gap = distance(center, target)
    height = abs(vec(target)[1])
    a, b = s.origin.xyz, s.ball.xyz
    w, u = ratio(gap, a[axis], b[axis])
    h, v = ratio(height, a[1], b[1])
    require(u is not None and v is not None, 'nonzero sum of magnitudes')
    return Shape(flat(target), gap, height, w, h, (u, v, 1.0) if x else (1.0, v, u))


def verify(c, record):
    slots(c, CHAR, {11: 0xB40680, 20: 0x47D770, 32: 0x47C750, 78: 0x534ED0})
    require(
        [indexed(c, 0x539E94, i, 0x539EDC) for i in (15, 16, 17)] == [0x538DD0, 0x535063, 0x539763], 'v78 cases'
    )
    for n in range(1, 15):
        axis = XZ.get(n, '')
        pc, *others = ARMS[axis] if axis else (0x539696, None, None, None, None, None)
        require(indexed(c, 0x53A074, n - 1, 0x53A080) == pc, 'rebound switches')
        record('board-axis', n, hx(pc), axis, *map(hx, others))
    for site in (0x538E65, 0x5392AC):
        for i, atom in enumerate(('ORIGIN', 'BALL')):
            pos = site + i * 0xC6
            require(string(c, pos) == 'TipIn' and string(c, pos + 0x5A) == atom, 'v78 bones')
    instructions(
        c,
        {
            0x534F01: 'fld1',
            0x534F09: 'fld1',
            0x534F11: 'fld1',
            0x534F2E: 'mov eax, dword ptr [edx + 0x50]',
            0x534F31: 'call eax',
            0x534F41: 'mov eax, dword ptr [edx + 0x80]',
            0x534F47: 'call eax',
            0x47C75E: 'fstp dword ptr [eax + 0x4c0]',
            0x47C767: 'add ecx, 0x4bc',
            0x47C779: 'call edx',
            0x47D785: 'add eax, 0xc',
            0x47D797: 'add edx, 0x18',
            0x47D79A: 'mov eax, dword ptr [ecx]',
            0x47D79C: 'mov dword ptr [edx], eax',
            0x47D79E: 'mov eax, dword ptr [ecx + 4]',
            0x47D7A1: 'mov dword ptr [edx + 4], eax',
            0x47D7A4: 'mov ecx, dword ptr [ecx + 8]',
            0x47D7A7: 'mov dword ptr [edx + 8], ecx',
            0x47D7AA: 'mov ecx, dword ptr [ebp - 0x238]',
            0x47D7B0: 'call 0x47cd80',
            0x534F58: 'sub edx, 1',
            0x534F61: 'cmp dword ptr [ebp - 0xad8], 0x36',
            0x534F74: 'movzx ecx, byte ptr [eax + 0x539edc]',
            0x534F7B: 'jmp dword ptr [ecx*4 + 0x539e94]',
            0x538DD0: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x538DE0: 'sub edx, 1',
            0x538DE9: 'cmp dword ptr [ebp - 0xe84], 0xd',
            0x538DF0: 'ja 0x539696',
            0x538DFC: 'movzx ecx, byte ptr [eax + 0x53a080]',
            0x538E03: 'jmp dword ptr [ecx*4 + 0x53a074]',
        },
    )
    instructions(
        c,
        {
            0x538E1C: 'call 0x43e550',
            0x538E31: 'cmp dword ptr [edx + 0x6d4], 0',
            0x538E38: 'je 0x5391a4',
            0x538E44: 'add eax, 0x64c',
            0x538E4F: 'add ecx, 0x598',
            0x538F0D: 'lea edx, [ebp - 0x414]',
            0x538F1A: 'call 0xb3b080',
            0x538FD3: 'lea ecx, [ebp - 0x3fc]',
            0x538FE0: 'call 0xb3b080',
            0x538FF7: 'fld dword ptr [edx + 0x59c]',
            0x53900F: 'call 0xfe0e92',
            0x539023: 'fstp dword ptr [ebp - 0x3ec]',
            0x539031: 'fstp dword ptr [eax + 0x59c]',
            0x53903D: 'add ecx, 0x4bc',
            0x53905E: 'add edx, 0x598',
            0x53907F: 'call 0x53a560',
            0x539084: 'fstp dword ptr [ebp - 0x3f0]',
            0x53908A: 'fld dword ptr [ebp - 0x40c]',
            0x5390A2: 'call 0xfe0e92',
            0x5390B6: 'fstp dword ptr [ebp - 0xa10]',
            0x5390BC: 'fld dword ptr [ebp - 0x3f4]',
            0x5390D4: 'call 0xfe0e92',
            0x5390E8: 'fstp dword ptr [ebp - 0xa18]',
            0x5390EE: 'fld dword ptr [ebp - 0x410]',
            0x539106: 'call 0xfe0e92',
            0x53911A: 'fstp dword ptr [ebp - 0xa20]',
            0x539120: 'fld dword ptr [ebp - 0x3f8]',
            0x539138: 'call 0xfe0e92',
            0x539146: 'fld dword ptr [ebp - 0xec8]',
            0x53914C: 'fadd dword ptr [ebp - 0xa20]',
            0x539152: 'fdivr dword ptr [ebp - 0x3ec]',
            0x539158: 'fstp dword ptr [ebp - 0xa28]',
            0x53915E: 'fld1',
            0x539160: 'fstp dword ptr [ebp - 0x408]',
            0x539166: 'fld dword ptr [ebp - 0xa28]',
            0x53916C: 'fstp dword ptr [ebp - 0x404]',
            0x539172: 'fld dword ptr [ebp - 0xa18]',
            0x539178: 'fadd dword ptr [ebp - 0xa10]',
            0x53917E: 'fdivr dword ptr [ebp - 0x3f0]',
            0x539184: 'fstp dword ptr [ebp - 0x400]',
            0x53918A: 'lea eax, [ebp - 0x408]',
            0x53919F: 'mov eax, dword ptr [edx + 0x50]',
            0x5391A2: 'call eax',
            0x5391D9: 'fldz',
            0x5391DF: 'fldz',
            0x5391E4: 'push 0',
            0x5391E7: 'fld dword ptr [0x1079ee4]',
            0x5391F1: 'fld1',
            0x539205: 'mov ecx, dword ptr [eax + 0x600]',
            0x53920C: 'push 0',
            0x53921C: 'mov edx, dword ptr [eax + 0x2c]',
            0x53921F: 'call edx',
        },
    )
    instructions(
        c,
        {
            0x539262: 'call 0x43e550',
            0x539277: 'cmp dword ptr [eax + 0x6d4], 0',
            0x53927E: 'je 0x5395ea',
            0x53928A: 'add ecx, 0x64c',
            0x539296: 'add edx, 0x598',
            0x539354: 'lea eax, [ebp - 0x44c]',
            0x539361: 'call 0xb3b080',
            0x53941A: 'lea edx, [ebp - 0x434]',
            0x539427: 'call 0xb3b080',
            0x53943E: 'fld dword ptr [eax + 0x59c]',
            0x539456: 'call 0xfe0e92',
            0x53946A: 'fstp dword ptr [ebp - 0x424]',
            0x539478: 'fstp dword ptr [ecx + 0x59c]',
            0x539484: 'add edx, 0x4bc',
            0x5394A5: 'add eax, 0x598',
            0x5394C5: 'call 0x53a560',
            0x5394CA: 'fstp dword ptr [ebp - 0x428]',
            0x5394D0: 'fld dword ptr [ebp - 0x448]',
            0x5394E8: 'call 0xfe0e92',
            0x5394FC: 'fstp dword ptr [ebp - 0xa44]',
            0x539502: 'fld dword ptr [ebp - 0x430]',
            0x53951A: 'call 0xfe0e92',
            0x53952E: 'fstp dword ptr [ebp - 0xa4c]',
            0x539534: 'fld dword ptr [ebp - 0x44c]',
            0x53954C: 'call 0xfe0e92',
            0x539560: 'fstp dword ptr [ebp - 0xa54]',
            0x539566: 'fld dword ptr [ebp - 0x434]',
            0x53957E: 'call 0xfe0e92',
            0x53958C: 'fld dword ptr [ebp - 0xf14]',
            0x539592: 'fadd dword ptr [ebp - 0xa54]',
            0x539598: 'fdivr dword ptr [ebp - 0x428]',
            0x53959E: 'fstp dword ptr [ebp - 0xa5c]',
            0x5395A4: 'fld dword ptr [ebp - 0xa5c]',
            0x5395AA: 'fstp dword ptr [ebp - 0x440]',
            0x5395B0: 'fld dword ptr [ebp - 0xa4c]',
            0x5395B6: 'fadd dword ptr [ebp - 0xa44]',
            0x5395BC: 'fdivr dword ptr [ebp - 0x424]',
            0x5395C2: 'fstp dword ptr [ebp - 0x43c]',
            0x5395C8: 'fld1',
            0x5395CA: 'fstp dword ptr [ebp - 0x438]',
            0x5395D0: 'lea ecx, [ebp - 0x440]',
            0x5395E5: 'mov edx, dword ptr [eax + 0x50]',
            0x5395E8: 'call edx',
            0x53961F: 'fldz',
            0x539625: 'fldz',
            0x53962A: 'push 0',
            0x53962D: 'fld dword ptr [0x1079ee4]',
            0x539637: 'fld1',
            0x53964B: 'mov eax, dword ptr [edx + 0x600]',
            0x539652: 'push 0',
            0x539662: 'mov eax, dword ptr [edx + 0x2c]',
            0x539665: 'call eax',
        },
    )
    reals(c, {0x5391E7: 0.1, 0x53962D: 0.1})
    witnesses(
        c,
        {
            242917: 'v355[0] = 1.0;',
            242920: '(*(void (__thiscall **)(_DWORD *, float *))(*this + 80))(this, v355);',
            242921: '(*(void (__thiscall **)(_DWORD *))(*this + 128))(this);',
            161997: '*(_DWORD *)(this + 36) = *a2;',
            161998: '*(_DWORD *)(this + 40) = a2[1];',
            161999: '*(_DWORD *)(this + 44) = a2[2];',
            161458: '*(this + 304) = 0.0;',
            243836: 'case 0xDu:',
            243840: 'if ( *(this + 437) != 0 )',
            243842: '*(this + 358) = *(this + 403);',
            243851: 'sub_B3B080(this, v372, *(this + 384), *v63, *v64, *v65);',
            243859: 'sub_B3B080(this, v374, *(this + 384), *v60, *v61, *v62);',
            243861: 'v59 = fabs(*((float *)this + 359));',
            243863: '*((float *)this + 359) = 0.0;',
            243871: 'v375 = 0.0;',
            243876: 'v196 = v376 / ((double)v55 + v56);',
            243879: 'v373[2] = v375 / ((double)v57 + v58);',
            243901: 'case 9u:',
            243904: 'case 0xCu:',
            243907: 'if ( *(this + 437) != 0 )',
            243918: 'sub_B3B080(this, v366, *(this + 384), *v51, *v52, *v53);',
            243926: 'sub_B3B080(this, v368, *(this + 384), *v48, *v49, *v50);',
            243938: 'v369 = 0.0;',
            243943: 'v195 = v369 / ((double)v43 + v44);',
            243945: 'v367[1] = v370 / ((double)v45 + v46);',
            954123: 'break;',
            954132: 'break;',
            954137: 'v15 = 1.0;',
            954143: 'break;',
            954152: 'if ( v8 > (double)v10 )',
            954158: 'v7 = (_DWORD *)(*(_DWORD *)(v13[14] + 12 * m) + 32 * v21 + 4);',
            954159: '*a2 = *v7;',
        },
    )


def report(c, tracks, board_clips, record, check):
    verify(c, record)
    samples = {}
    rows = table('號', '清單', '取鍵／實播 index', '格', '軸', '分母（平／高）', '縮放 X,Y,Z')
    for n, tag in product(XZ, LISTS):
        clips = board_clips[16, n, tag]
        for i, q in enumerate(clips):
            k = q.source, q.index
            sample = checked_sample(q, tracks[k], 'TipIn')
            require(sample and k not in samples, 'one 16 clip')
            samples[k] = sample
            for part, bone in (('ORIGIN', sample.origin), ('BALL', sample.ball)):
                record(
                    'board-track',
                    n,
                    tag,
                    i,
                    q.key,
                    int(i == 0),
                    int(i == len(clips) - 1),
                    sample.event_offset,
                    number(sample.position),
                    sample.key,
                    part,
                    bone.track,
                    bone.keys,
                    bone.offset,
                    number(bone.first),
                    fmt(bone.xyz),
                )
        q = clips[0]
        s = samples[q.source, q.index]
        for short, value in product(range(2), repeat=2):
            first, second = vectors((-9.25, 0, 0), (-10.135635, 3.296749, 0.23507215), short)
            r = shape(n, value, first, second, s)
            record(
                'board-shape',
                n,
                tag,
                short,
                value,
                fmt(first),
                fmt(second),
                q.key if value else '',
                s.key if value else None,
                XZ[n],
                number(r.gap),
                number(r.high),
                r.width,
                r.height,
                show(r.point),
                fmt(r.scale),
            )
            if value and not short and (tag == 'M' or n in (1, 9, 13)):
                rows.append(
                    row(
                        n,
                        tag,
                        f'{q.index}／{clips[-1].index}',
                        s.key,
                        XZ[n],
                        f'{r.width:.8g}／{r.height:.8g}',
                        fmt(r.scale),
                    )
                )
    require(samples.keys() == tracks.keys() and len(samples) == 24, 'all rebound tracks')
    document(
        'shape',
        '朝前的 1 和 9，縮放軸卻不同',
        [
            [
                '## 先回 1，才有第二次縮放',
                '',
                '`49DC8B → 534ED0` 先對 C.v20 交 (1,1,1)，C.v32 會把 C+1216 清零。按組減一，第 16 組落 `538DD0`，再按號減一。1、3、13、14 即 Z 臂，5、7、9 到 12 即 X 臂。2、4、6、8 落後備，沒有以下計算。',
                '* 這兩臂用 [43E550](board-clips.md) 選出的**實際號**，+1748 非零才把 C+1612 抄到 +1432，以 `B3B080` 分取 TipIn 的 ORIGIN、BALL。存 h=|+1436|，把 **+1436** 歸零。+1616 並未跟著清。以 +1432 和 +1212 量 XZ 距 d。`539084/5394CA` 真的存了 `53A560` 返回，不能用 C 的 `v375 / v369 = 0`。',
                '* 令 S(i)=|ORIGIN.i|+|BALL.i|。X 臂交 `(d/S(X), h/S(Y), 1)`，Z 臂交 `(1, h/S(Y), d/S(Z))`。由 `47D770` 寫 +36/+40/+44。兩臂不管有沒有重算，仍交 v11，倍率 1、過渡參數 .1f、零延後。改比例不是把通知時間也乘進去。',
            ],
            [
                '## 分開查檔案、格與位置',
                '',
                '固定第一點 (−9.25,0,0)、第二點取第 14 步 M 預測，6A68 關。此處刻意給所有號**相同的兩點**，不表示能從這裡提出各號，13／14 也不由 [50ED70](board-style.md) 選。',
                *rows,
                '',
                '`board-track` 含 24 段的兩軌。以 `source#index` 接 `board-clips`，鍵是 f(frames×事件比例) 就近整數，正半取大；`offset` 指該 32 B 鍵的開頭，第一值另列，XYZ 從其 +4 起。`B3B080` 首組、首同名、首同鍵名；未命中鍵名時初值 1 不保證可取。本批均命中且兩分母皆非零。',
                '這是 C 的縮放輸入，不是把靜態兩個檔案三元組相加求**世界球位**。`50F930` 另取更新時的 ORIGIN，畫面還有[自己的通知](board-render.md)。',
            ],
        ],
        check,
    )
    return samples
