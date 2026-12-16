"""From Game.v13 to a local scene-stop. Distinguish the saved type, current object and pending pair."""

from itertools import product

from client import instructions, require, row, table
from clocks import number
from creation_ui import csv, witnesses
from opening_probe import direct, document, slot
from opening_selection import chain, label, normalize, opening

TABLES = {
    'opening-calls': 'target caller callVA',
    'opening-entry': 'other11B6C74 mode4740 layout4760 count4752 low11B6970 toss11B6A6C allow11B687C flag6744 replay11B69A8 Q placement branch phase128 v9VA',
    'opening-ticks': 'sample step layout4760 keyBefore root cutBefore timeBefore dt sameCamera cameraTime path cutCall keyAfter timeAfter new58 v12Type phase128',
    'opening-view': 'value armVA slot callVA fn writes788 writes792',
    'opening-end': 'layout4760 savedType flag11B6A6C armed840 phase128 clear481570 viewQuery overtimeV21 ui5Commands',
}
CALLS = {
    0x5D8640: (0x9A00C3, 0x9A0503, 0xA0D4C4, 0xA0F72D),
    0x5D7A60: (
        0x5D7761,
        0x9A028B,
        0x9A0345,
        0x9A0561,
        0x9A0747,
        0xA0D77E,
        0xA0D838,
        0xA0D8C2,
        0xA0F78B,
        0xA0F98F,
        0xA411D2,
    ),
    0x5D8AE0: (
        0x9A02B1,
        0x9A036B,
        0xA0D7A4,
        0xA0D85E,
        0xA0D8E8,
        0xA411F8,
        0xA48FF1,
        0xA4A713,
        0xA4B5BE,
        0xA4B5EB,
    ),
    0x5D5B90: (0x9793DC, 0x986E45, 0xA161F0),
    0x5D8AC0: (0x91911A, 0x979471, 0x986EDA, 0xA1628B, 0xA350F9, 0xA35140),
    0x5D8280: (0x5D5C39, 0xA3517A),
    0x5D7700: (0x5D5C41,),
}
VIEW = (
    (0xA34E20, 18, 0xA34E31, 0xA14500),
    (0xA34E35, 17, 0xA34E46, 0xA13DD0),
    (0xA34E4A, 20, 0xA34E5B, 0xA14870),
    (0xA34E5F, 19, 0xA34E70, 0xA147D0),
    (0xA34E74, None, 0xA34E7A, 0xA14430),
    (0xA34E81, None, 0xA34E87, 0xA14360),
    (0xA34E8E, None, 0xA34E94, 0xA14100),
    (0xA34E9B, None, 0xA34EA1, 0xA14230),
)


def arrange(layout, count, low, toss):
    """Only for I+4740=0. If the outer flag is on, even a failed count bypasses A0DB50."""
    if toss:
        return 'A0E5C0' if count >= (2 if low else 6) else 'A0DD10'
    return 'A0DB50' if layout == 2 else 'A0DD10'


def entrance(other, mode, layout, count, low, toss, allow, special, replay, q):
    """Last writes/calls in the selected Game.v13 region with stable input reads."""
    if other:
        return None, '11B6C74', 1, None
    if mode:
        return None, '4740', 1, None
    place = arrange(layout, count, low, toss)
    if allow and special:
        return place, '6744', 1, None
    if replay and q == 2:
        return place, 'Q', 2, None
    return place, 'v9', 2, 'A0C619' if replay else 'A0C636'


def finish(layout, saved, toss, armed):
    """A34D10 inline effects only. saved is the pre-tick type, even if it is -1."""
    normal = saved in (0, 1)
    clear = bool(toss and armed and (normal or saved == 5))
    return (5 if layout == 1 else 4), int(clear), int(normal), int(saved == 5), ('2,7' if normal else '7')


def tick(duration, cuts, elapsed, dt, same, camera_time):
    """5D5B90 for positive local durations and exactly representable test values, before the v3 post-test."""
    require(duration > 0 and min(elapsed, dt) >= 0, 'scene tick domain')
    if elapsed / duration < 1:
        index = None
        for i, start in enumerate(cuts):
            if elapsed <= start:
                break
            index = i
        return 'advance', index, elapsed + dt
    if same and camera_time < duration:
        return 'camera', None, elapsed
    return 'stop', None, 0


def examples(scenes, record):
    section = [
        '## 先比再加，過了根時間還要看鏡頭',
        '',
        '假設場景都載到、cut 起點取檔值、Δ=1。手給鏡頭值，不用 CAM 幀數內插。`—` 沒有當前段或 cut。',
        *table(
            '例',
            '輪',
            '先存',
            '前 +144',
            '同鏡頭時間',
            '走法',
            '呼叫 cut',
            '後段',
            '後 +144',
            '新 5,8',
            'v12 入型',
            'L+128',
        ),
    ]
    for name, layout, a, b, delay in [
        ('兩段', 0, 1, 1, False),
        ('鏡頭慢', 0, 3, -1, True),
        ('再接', 1, 1, 2, False),
    ]:
        _, raw = opening('Room', layout, a, b)
        order = chain(layout, normalize(*raw))
        j = 0
        already = False
        elapsed = 0
        cut = None
        for step in range(1, 18):
            key = order[j]
            scene = scenes[key]
            old = elapsed
            prior = cut
            same = cut is not None
            camera = elapsed - int(delay and same and elapsed >= scene.seconds)
            path, i, elapsed = tick(scene.seconds, [p.time for p in scene.cuts], elapsed, 1, same, camera)
            call = None
            if path == 'stop':
                cut = None
                j += 1
            elif path == 'advance':
                if i != cut:
                    call = i
                cut = i
            else:
                delay = False
            next_key = label(order[j : j + 1])
            cmd = int(not already and elapsed >= 2)
            already = already or bool(cmd)
            last = j == len(order)
            saved = key[0] if last else None
            phase = finish(layout, saved, 0, 0)[0] if last else 2
            cam = camera if same else None
            record(
                'opening-ticks',
                name,
                step,
                layout,
                label((key,)),
                scene.seconds,
                prior,
                old,
                1,
                int(same),
                cam,
                path,
                call,
                next_key,
                elapsed,
                cmd,
                saved,
                phase,
            )
            section.append(
                row(
                    name,
                    step,
                    label((key,)),
                    old,
                    cam if same else '—',
                    path,
                    '—' if call is None else call,
                    next_key or '—',
                    elapsed,
                    cmd,
                    '—' if saved is None else saved,
                    phase,
                )
            )
            if last:
                break
        require(last and already, 'sample completion')
    section.extend(
        [
            '',
            '第 1 輪的 +144 是 0，**還不大於** cut 0 的 0。先 `5D7A60` 設鏡頭，並非同時套用 `5D5D00` 的角色。第 2 輪才換 cut，這輪加完已能排 `(5,8)`。以 Δ=1 只是為了手算。',
            '到期若 +140 非空、`5A3A70()` 等於 cut+40 且 cut+428 仍小於根時間，就不再加 Δ，這輪也不收掉場景。表中「鏡頭慢」只留一次。',
            '若停，`5D8280` 清 +136/+140、首鍵及 +144，但未清第二鍵。正常途徑緊跟 `5D7700`，若接上下一段，這輪不呼 v12，沒有多餘 Δ 帶入。再接例採 [0:6、0:7 的 XML 對照](opening-selection.md)。',
        ]
    )
    return section


def verify(c, record):
    direct(c, 'opening-calls', CALLS, record)
    for layer, update, start, end in [
        ('Game', 0xA15760, 0xA0F5F0, 0xA0D0C0),
        ('GamePractice', 0x986C80, 0x9A03B0, 0x99FE60),
        ('GamePlayGround', 0x979240, 0x97FAE0, 0x97FAF0),
    ]:
        for index, fn in ((3, update), (9, start), (10, end), (12, 0xA34D10)):
            slot(c, layer, index, fn)
    slot(c, 'Game', 7, 0xA0DD10)
    slot(c, 'Game', 13, 0xA0B870)
    slot(c, 'Game', 21, 0xA14910)
    require(number(c, 0x111E330) == 1 and number(c, 0x111E350) == 2, 'ratio and command thresholds')
    instructions(
        c,
        {
            0xA0B924: 'mov dword ptr [ecx + 0x390], 0xffffffff',
            0xA0B934: 'mov dword ptr [edx + 0x394], 0xffffffff',
            0xA0B944: 'mov byte ptr [eax + 0x64], 0',
            0xA0B9D5: 'cmp dword ptr [0x11b6c74], 0',
            0xA0BE43: 'mov dword ptr [ecx + 0x80], 1',
            0xA0C204: 'cmp dword ptr [ecx + 0xc], 0',
            0xA0C214: 'mov dword ptr [edx + 0x80], 1',
            0xA0C2A9: 'call 0x5bbb30',
            0xA0C33C: 'mov dword ptr [ecx + 0x80], 2',
            0xA0C34C: 'mov byte ptr [edx + 0x360], 1',
            0xA0C37E: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA0C38A: 'cmp dword ptr [ebp - 0x13c], 2',
            0xA0C399: 'mov dword ptr [eax + 0x354], 2',
            0xA0C3D5: 'cmp dword ptr [0x11b6970], 0',
            0xA0C3DE: 'mov dword ptr [ebp - 0x6c], 2',
            0xA0C3E7: 'mov dword ptr [ebp - 0x6c], 6',
            0xA0C3EE: 'cmp dword ptr [0x11b6a6c], 0',
            0xA0C3F5: 'je 0xa0c42d',
            0xA0C3FA: 'cmp dword ptr [ecx + 0xc], 0',
            0xA0C403: 'mov eax, dword ptr [edx + 0x18]',
            0xA0C406: 'cmp eax, dword ptr [ebp - 0x6c]',
            0xA0C409: 'jl 0xa0c418',
            0xA0C411: 'call 0xa0e5c0',
            0xA0C426: 'mov eax, dword ptr [edx + 0x1c]',
            0xA0C429: 'call eax',
            0xA0C42B: 'jmp 0xa0c48d',
            0xA0C464: 'cmp dword ptr [ebp - 0x144], 2',
            0xA0C46B: 'jne 0xa0c47a',
            0xA0C473: 'call 0xa0db50',
            0xA0C488: 'mov eax, dword ptr [edx + 0x1c]',
            0xA0C48B: 'call eax',
            0xA0C48D: 'cmp dword ptr [0x11b687c], 0',
            0xA0C4C5: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA0C4DA: 'je 0xa0c570',
            0xA0C4E6: 'mov dword ptr [ecx + 0x80], 1',
            0xA0C4F8: 'fstp dword ptr [edx + 0x38c]',
            0xA0C504: 'mov dword ptr [eax + 0x390], 0xffffffff',
            0xA0C54C: 'mov edx, dword ptr [eax + 0x48]',
            0xA0C59B: 'mov ecx, dword ptr [eax + 0x3c4]',
            0xA0C5CF: 'mov ecx, dword ptr [eax + 0x3c8]',
            0xA0C5D8: 'cmp dword ptr [0x11b69a8], 0',
            0xA0C5E6: 'call 0xa01000',
            0xA0C5EB: 'cmp eax, 2',
            0xA0C5EE: 'jne 0xa0c600',
            0xA0C5F8: 'fstp dword ptr [edx + 0x38c]',
            0xA0C616: 'mov edx, dword ptr [eax + 0x24]',
            0xA0C619: 'call edx',
            0xA0C633: 'mov edx, dword ptr [eax + 0x24]',
            0xA0C636: 'call edx',
        },
    )
    instructions(
        c,
        {
            0xA0F6C9: 'mov dword ptr [eax + 0x390], ecx',
            0xA0F6D8: 'mov dword ptr [edx + 0x394], eax',
            0xA0F6E6: 'fstp dword ptr [ecx + 0x38c]',
            0xA0F6EC: 'push 0',
            0xA0F6EE: 'push -1',
            0xA0F6F6: 'mov eax, dword ptr [edx + 0x394]',
            0xA0F703: 'mov edx, dword ptr [ecx + 0x390]',
            0xA0F726: 'mov eax, dword ptr [edx + 0x50]',
            0xA0F729: 'call eax',
            0xA0F738: 'cmp dword ptr [ecx + 0x390], 0',
            0xA0F747: 'cmp dword ptr [edx + 0x390], 1',
            0xA0F74E: 'jne 0xa0f7b3',
            0xA0F7B9: 'cmp dword ptr [ecx + 0x390], 5',
            0xA0F99A: 'mov dword ptr [ecx + 0x80], 2',
            0xA0D383: 'mov dword ptr [eax + 0x390], ecx',
            0xA0D392: 'mov dword ptr [edx + 0x394], eax',
            0xA0D7AF: 'fstp dword ptr [ecx + 0x38c]',
            0xA0D869: 'fstp dword ptr [ecx + 0x38c]',
            0xA0D8F3: 'fstp dword ptr [ecx + 0x38c]',
            0xA0DA1D: 'mov dword ptr [eax + 0x80], 2',
            0x5D7A9F: 'call 0x5d74d0',
            0x5D7AA7: 'cmp dword ptr [ebp - 0x6c], 0',
            0x5D7AAD: 'jmp 0x5d81e2',
            0x5D7D6A: 'mov dword ptr [edx + 0x3c4], eax',
            0x5D7D79: 'mov dword ptr [ecx + 0x3c8], edx',
            0x5D7D88: 'mov dword ptr [eax + 0x88], ecx',
            0x5D7D94: 'mov dword ptr [edx + 0x8c], 0',
            0x5D7DA4: 'fldz',
            0x5D7DA6: 'fstp dword ptr [eax + 0x90]',
            0x5D80D2: 'call 0x5d1cc0',
            0x5D80EB: 'call 0x578b30',
            0x5D815F: 'call 0xb960f0',
            0x5D817D: 'call 0x5a3a70',
            0x5D60D9: 'mov dword ptr [ecx + 0x8c], edx',
            0x5D8ACC: 'cmp dword ptr [eax + 0x88], 0',
            0x5D8AD3: 'setne cl',
        },
    )
    instructions(
        c,
        {
            0x5D5B9C: 'cmp dword ptr [eax + 0x88], 0',
            0x5D5BA3: 'je 0x5d5cf5',
            0x5D5BB2: 'call 0x5d1d50',
            0x5D5BBA: 'fdivr dword ptr [edx + 0x90]',
            0x5D5BC6: 'fcomp qword ptr [0x111e330]',
            0x5D5BCE: 'test ah, 1',
            0x5D5BD1: 'jne 0x5d5c4b',
            0x5D5BD6: 'cmp dword ptr [eax + 0x8c], 0',
            0x5D5BDF: 'call 0x5a3a70',
            0x5D5BF0: 'add edx, 0x28',
            0x5D5BF3: 'cmp dword ptr [ebp - 8], edx',
            0x5D5BF6: 'jne 0x5d5c29',
            0x5D5C01: 'fld dword ptr [ecx + 0x1ac]',
            0x5D5C13: 'call 0x5d1d50',
            0x5D5C1B: 'fcompp',
            0x5D5C1F: 'test ah, 5',
            0x5D5C22: 'jp 0x5d5c29',
            0x5D5C24: 'jmp 0x5d5cf5',
            0x5D5C59: 'mov dword ptr [ebp - 0x10], 0',
            0x5D5C7B: 'call 0x5d1d70',
            0x5D5C83: 'jge 0x5d5cc6',
            0x5D5C92: 'call 0x5d1cc0',
            0x5D5C9C: 'fld dword ptr [ecx + 0x90]',
            0x5D5CA2: 'fcompp',
            0x5D5CA6: 'test ah, 0x41',
            0x5D5CA9: 'jne 0x5d5cc2',
            0x5D5CB8: 'call 0x5d1cc0',
            0x5D5CCF: 'cmp edx, dword ptr [ebp - 0x10]',
            0x5D5CD2: 'je 0x5d5ce0',
            0x5D5CDB: 'call 0x5d5d00',
            0x5D5CE3: 'fld dword ptr [ecx + 0x90]',
            0x5D5CE9: 'fadd dword ptr [ebp + 8]',
            0x5D5CEF: 'fstp dword ptr [edx + 0x90]',
            0x5D828C: 'cmp dword ptr [eax + 0x3cc], -1',
            0x5D8298: 'cmp dword ptr [ecx + 0x3d0], -1',
            0x5D82AE: 'mov dword ptr [edx + 0x88], 0',
            0x5D82BB: 'mov dword ptr [eax + 0x8c], 0',
            0x5D82C8: 'mov dword ptr [ecx + 0x3c4], 0xffffffff',
            0x5D82D5: 'mov dword ptr [edx + 0x3c8], 0xffffffff',
            0x5D82E4: 'fstp dword ptr [eax + 0x90]',
            0xA157D8: 'cmp dword ptr [eax + 0x1c70], 1',
            0xA157ED: 'call 0xa2c910',
            0xA157F2: 'jmp 0xa170d0',
            0xA16184: 'cmp dword ptr [ecx + 0x80], 2',
            0xA161BC: 'mov ecx, dword ptr [eax + 0x3c4]',
            0xA161FB: 'movzx edx, byte ptr [ecx + 0x64]',
            0xA1622E: 'fld dword ptr [ecx + 0x90]',
            0xA16240: 'fcomp qword ptr [0x111e350]',
            0xA16248: 'test ah, 1',
            0xA1624B: 'jne 0xa16268',
            0xA1624D: 'push 0',
            0xA1624F: 'push 8',
            0xA16251: 'push 5',
            0xA16259: 'call 0xa1a820',
            0xA16264: 'mov byte ptr [edx + 0x64], 1',
            0xA16295: 'jne 0xa162b1',
            0xA16297: 'mov edx, dword ptr [ebp - 0xc098]',
            0xA162AC: 'mov eax, dword ptr [edx + 0x30]',
            0xA162AF: 'call eax',
            0x979495: 'mov dword ptr [eax + 0x80], 4',
            0x9794D0: 'call 0x5bbb30',
            0x986EFE: 'mov dword ptr [eax + 0x80], 4',
            0x986F39: 'call 0x5bbb30',
        },
    )
    instructions(
        c,
        {
            0xA34D35: 'fstp dword ptr [eax + 0x38c]',
            0xA34D66: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA34D72: 'cmp dword ptr [ebp - 0x2020], 1',
            0xA34D81: 'mov dword ptr [eax + 0x80], 5',
            0xA34D93: 'mov dword ptr [ecx + 0x80], 4',
            0xA34D9D: 'cmp dword ptr [ebp + 8], 0',
            0xA34DA1: 'je 0xa34dad',
            0xA34DA3: 'cmp dword ptr [ebp + 8], 1',
            0xA34DA7: 'jne 0xa34f2b',
            0xA34DAD: 'cmp dword ptr [0x11b6a6c], 0',
            0xA34DBC: 'movzx eax, byte ptr [edx + 0x348]',
            0xA34DC7: 'push 0',
            0xA34DD5: 'call 0x481570',
            0xA34DFB: 'call 0x5bbb30',
            0xA34E06: 'cmp dword ptr [ebp - 0x2028], 7',
            0xA34E0D: 'ja 0xa34ea6',
            0xA34E19: 'jmp dword ptr [ecx*4 + 0xa35040]',
            0xA34E2E: 'mov edx, dword ptr [eax + 0x48]',
            0xA34E43: 'mov eax, dword ptr [edx + 0x44]',
            0xA34E58: 'mov eax, dword ptr [edx + 0x50]',
            0xA34E6D: 'mov eax, dword ptr [edx + 0x4c]',
            0xA34EEE: 'add ecx, 0x308',
            0xA34EF5: 'push 2',
            0xA34F0B: 'call edx',
            0xA34F12: 'call 0xa01000',
            0xA34F17: 'cmp eax, 2',
            0xA34F24: 'call 0xa39780',
            0xA34F2B: 'cmp dword ptr [ebp + 8], 5',
            0xA34F31: 'cmp dword ptr [0x11b6a6c], 0',
            0xA34F40: 'movzx ecx, byte ptr [eax + 0x348]',
            0xA34F59: 'call 0x481570',
            0xA34F6C: 'mov eax, dword ptr [edx + 0x54]',
            0xA34F6F: 'call eax',
            0xA3501C: 'push 7',
            0xA3502C: 'call edx',
            0x5BBB3C: 'add eax, 0x1278',
            0x5BBB50: 'cmp dword ptr [ebp - 8], 0',
            0x5BBB62: 'cmp dword ptr [ebp - 0xc], 2',
            0x5BBB6B: 'mov eax, dword ptr [edx + 0x44]',
            0x5BBB73: 'mov eax, dword ptr [eax + 0x48]',
            0xA350CD: 'mov edx, dword ptr [ecx + 0x3c4]',
            0xA35119: 'cmp dword ptr [ebp - 0x18], -1',
            0xA3511D: 'je 0xa35196',
            0xA3514A: 'je 0xa35196',
            0xA35191: 'mov edx, dword ptr [eax + 0x30]',
            0xA35194: 'call edx',
            0xA35246: 'mov dword ptr [edx + 0x80], 1',
        },
    )
    witnesses(
        c,
        {
            813669: '+ 100',
            813878: 'if ( *(_DWORD *)(v92 + 12) != 0 )',
            813905: '[32]',
            813925: '>= v86',
            813927: 'sub_A0E5C0',
            813937: 'sub_A0DB50',
            813941: '[7]',
            813949: '[32]',
            813965: '== 2',
            813968: '[9]',
            815113: 'sub_5D8640',
            815155: 'sub_5D7A60',
            327110: 'sub_5D74D0',
            327249: 'sub_5D1CC0',
            325958: '< 1.0',
            325963: '> (double)*',
            325969: 'sub_5D5D00',
            325974: '428',
            325977: 'sub_5D8280',
            325978: 'sub_5D7700',
            818370: '== 2',
            818372: '964',
            818374: 'sub_5D5B90',
            818378: '>= 2.0',
            818380: '5, 8, 0',
            818385: '!sub_5D8AC0',
            818386: '+ 48',
            830848: '+ 227',
            830867: 'sub_5BBB30',
            830898: '+ 194',
            830907: 'v8',
            744194: '+ 128',
            749571: '+ 128',
            312738: '+ 1190',
        },
    )


def views(c, record):
    lines = [
        '## v12 是收場，不是開鐘',
        '',
        '`Game.v12 = A34D10` 清 L+908，K=1 寫 L+128=5，其餘寫 4。入型 0/1 才按 `5BBB30` 分派下表並給 UI5 命令 2（L+776 的四個位元組），Q=2 另呼 `A39780(0)`。型 5 走 v21；−1 不等於 0。尾端都提命令 7。',
        '`5BBB30` 對 K=0/2 取 I+4796，其他取 I+4800。只列各函式內 L+788/+792 的常數寫點，不斷言每條路都寫，也不是選到的開場型。',
        *table('值', '分支', '槽', '呼叫點', '函式', '+788', '+792'),
    ]
    for i, (arm, index, pc, fn) in enumerate(VIEW):
        require(c.u32(0xA35040 + i * 4) == arm, 'view switch')
        if index is not None:
            slot(c, 'Game', index, fn)
        code = {p: (op, arg) for p, op, arg in c.asm(0xA34D10)}
        require(
            code[pc][0] == 'call'
            and (code[pc][1] == hex(fn) if index is None else code[pc][1] in ('eax', 'edx')),
            'view arm',
        )
        values = []
        for off in (788, 792):
            writes = {
                int(arg.split(', ')[-1], 0)
                for _, op, arg in c.asm(fn)
                if op == 'mov' and f'+ {off:#x}], ' in arg and arg.split(', ')[-1][0].isdigit()
            }
            values.append(csv(sorted(writes)))
        require(values[0] == '11' and values[1], 'view pair')
        rec = (i, f'{arm:X}', index, f'{pc:X}', f'{fn:X}', *values)
        record('opening-view', *rec)
        lines.append(row(*('直接' if v is None else v for v in rec)))
    for case in product(range(3), (-1, 0, 1, 2, 3, 4, 5, 13), range(2), range(2)):
        record('opening-end', *case, *finish(*case))
    lines.extend(
        [
            '',
            '型 0/1 或 5，`11B6A6C`、L+840 皆非零還見球的 `481570(0)`，不等於清 L+840。',
            '**另一個停點**：Game 收 6602，先查型不等於 −1 且仍有 +136，才 `A3517A → 5D8280`、`A35194 → v12`。中間沒有 `5D7700` 續播。後面另寫 L+128=1，不能把中途的 4/5 當最終值。',
            'Practice、PlayGround 也有同一個 v12 槽值，但在各自 v3 看到 +136 空時是內聯寫 4（986EFE、979495），不是透過該槽。見 [UI5](opening-hud.md) 與 [6602](opening-start.md)。',
            '表：`opening-entry`、`opening-calls`、`opening-ticks`、`opening-view`、`opening-end`。',
        ]
    )
    return lines


def report(c, scenes, record, check):
    verify(c, record)
    first = [
        '## 同樣排了 Game，不一定會呼叫 v9',
        '',
        '沿 [6024 所在的 Game.v13](room-transition.md) 往下，K=I+4760、N=I+4752、Q=`A01000()`。下表首兩列未走一般分路；其餘先看站位，再看另兩個出口。',
        *table(
            '6C74',
            '4740',
            'K',
            'N',
            '6970',
            '6A6C',
            '687C',
            '6744',
            '69A8',
            'Q',
            '站位',
            '分路',
            'L+128',
            'v9 呼叫點',
        ),
    ]
    cases = [(1, 0, 0, 6, 0, 1, 1, 0, 1, 1), (0, 128, 0, 6, 0, 1, 1, 0, 1, 1)]
    for k, n, low, toss in product(range(3), (1, 2, 5, 6), (0, 1), (0, 1)):
        for flags in ((1, 0, 1, 1), (1, 0, 0, 2), (1, 0, 1, 2), (1, 1, 1, 2), (0, 1, 1, 1)):
            cases.append((0, 0, k, n, low, toss, *flags))
    for j, case in enumerate(cases):
        out = entrance(*case)
        record('opening-entry', *case, *out)
        if (
            j < 2
            or (case[2:6] == (0, 6, 0, 1))
            or (
                case[2] == 2
                and case[3:6] in ((5, 0, 1), (5, 1, 1), (5, 1, 0))
                and case[-1] == 1
                and not case[7]
            )
        ):
            first.append(row(*(x if x is not None else '—' for x in case + out)))
    first.extend(
        [
            '',
            '四碼表頭是 11B 前綴的全域位址（4740、6744 除外）。`11B6C74=0`、I+4740=0，L+128 先置 2。`11B6A6C` 開而人數不足時，**即使 K=2 也走 v7**。687C 開且 6744 非零又寫 1 並提早回傳。69A8 開、Q=2 的出口只清 L+908，不在這裡呼 v9。',
            'Game.v9 `A0F5F0` 先提 UI5 命令 7，存場景系統首鍵到 L+912/916、清 L+908，經 `5D8640` [配人](opening-cast.md)，0/1 與 5 分別有 `5D7A60`。末尾寫 L+128=2。並沒有在這裡把秒數抄到 L+908；v10 的結尾、`A41160` 的型 13 才另見 `5D8AE0`。',
            'Game.v3 `A15760` 排除 I+7280=1 早退後，走到 L+128=2：先存當前型，再 `5D5B90`。L+100=0 且更新後的場景 +144 ≥2 才排 `A1A820(5,8,0)` 並置 L+100。`5D8AC0` 的 setne 是 **+136 非空**，回 0 才把先存的型交給 v12。',
        ]
    )
    document(
        'player', 'Game 開場：兩秒提示、換段與停止', [first, examples(scenes, record), views(c, record)], check
    )
