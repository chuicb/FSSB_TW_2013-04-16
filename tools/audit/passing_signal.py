"""Separate the K1 toggle from the UI timer populated by a same-team notification."""

from itertools import product

from client import instructions, require, row, single, table
from court_queue import LAYERS
from creation_ui import witnesses
from lobby_ui import panel, screen
from opening_probe import compact, direct, string
from passing_probe import CHAR, document, indexed, literal, slots

TABLES = {
    'passing-signal-calls': 'target caller callVA',
    'passing-signal': 'layout4760 old2252 old2256 key19 next2252 next2256 clear2220 send1304 dt end2252 end2256',
    'passing-balloon': 'mode4740 sameTeam screen cmd key index value timerOff otherOff init dt show hide remaining',
    'passing-balloon-ui': 'path widget index image source key target',
}
CALLS = {0x4B3310: (0x4CE3C9,), 0xA38D40: (0x4B37DF,), 0x692200: (0x690187, 0x932EE5, 0x93C592)}


def toggle(k, flag, elapsed, pressed):
    if pressed and k == 1:
        return int(not flag), elapsed, True
    return flag, elapsed, False


def expire(flag, elapsed, dt):
    if flag:
        elapsed = single(single(elapsed) + single(dt))
        if elapsed > 4:
            return 0, 0.0
    return flag, elapsed


def display(mode):
    return 60 if mode & 16 else 52 if mode else 5


def balloon(t, dt):
    """One isolated slot after the priority comparisons, with G+648 present."""
    left = single(t - dt) if t > 0 else t
    return int(t > 0), int(left <= 0), left


def verify(c, rx, tx):
    instructions(
        c,
        {
            0x5AA8A3: 'mov dword ptr [ecx + 0x135c], 0x21',
            0xB2B9D4: 'push 0x19',
            0xB2B9D6: 'push 0x18',
            0xB2B9E8: 'call 0xb2cb60',
            0xB2BA0A: 'mov byte ptr [edx + 0x33], cl',
            0xB2BA1B: 'call 0xb2cc60',
            0xB2BA25: 'call 0xb2ccb0',
            0xB2CC6A: 'movzx ecx, byte ptr [eax + 0x80]',
            0xB2CC75: 'push 0x20',
            0xB2CC7F: 'mov edx, dword ptr [eax + 0x14]',
            0xB2CC8F: 'mov byte ptr [ecx + 0x80], 0',
            0xB2CC98: 'push 0x13',
            0xB2CCA2: 'mov edx, dword ptr [eax + 0x14]',
            0xB2CCB7: 'push 0x13',
            0xB2CCC6: 'push 0x20',
            0x4CE389: 'movzx ecx, byte ptr [eax + 0x2bc]',
            0x4CE397: 'call 0x4ba640',
            0x4CE3A7: 'movzx ecx, byte ptr [eax + 0x2ae]',
            0x4CE3BB: 'movzx ecx, byte ptr [eax + 0x2d2]',
            0x4CE3C9: 'call 0x4b3310',
            0x4B3381: 'call 0x5813c0',
            0x4B36F4: 'push 0x13',
            0x4B3704: 'mov eax, dword ptr [edx + 0x154]',
            0x4B3711: 'je 0x4b4d2e',
            0x4B3717: 'push 0x13',
            0x4B371F: 'call 0x541b60',
            0x4B3724: 'push 0x20',
            0x4B372C: 'call 0x541b60',
            0x4B375C: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4B3768: 'cmp dword ptr [ebp - 0x19c], 1',
            0x4B376F: 'jne 0x4b37e9',
            0x4B3777: 'movzx eax, byte ptr [edx + 0x8cc]',
            0x4B3780: 'je 0x4b379f',
            0x4B3788: 'mov byte ptr [ecx + 0x8cc], 0',
            0x4B3797: 'fstp dword ptr [edx + 0x8ac]',
            0x4B37A5: 'mov byte ptr [eax + 0x8cc], 1',
            0x4B37B4: 'fstp dword ptr [ecx + 0x8ac]',
            0x4B37C0: 'movzx eax, byte ptr [edx + 0x8cc]',
            0x4B37C7: 'push eax',
            0x4B37CB: 'call 0x5807f0',
            0x4B37D0: 'mov ecx, dword ptr [eax]',
            0x4B37D2: 'push ecx',
            0x4B37DF: 'call 0xa38d40',
            0x4B37EF: 'call 0x53dbc0',
            0x57A617: 'fstp dword ptr [eax + 0x8ac]',
            0x57A684: 'mov byte ptr [edx + 0x8cc], 0',
            0x57A6A0: 'fstp dword ptr [ecx + 0x8d0]',
            0x485A55: 'movzx ecx, byte ptr [eax + 0x8cc]',
            0x485A5E: 'je 0x485aaf',
            0x485A66: 'fld dword ptr [edx + 0x8d0]',
            0x485A6C: 'fadd dword ptr [ebp + 8]',
            0x485A75: 'fstp dword ptr [eax + 0x8d0]',
            0x485A81: 'fld dword ptr [ecx + 0x8d0]',
            0x485A87: 'fcomp qword ptr [0x107ab58]',
            0x485A8F: 'test ah, 0x41',
            0x485A92: 'jne 0x485aaf',
            0x485A9A: 'mov byte ptr [edx + 0x8cc], 0',
            0x485AA9: 'fstp dword ptr [eax + 0x8d0]',
        },
    )
    instructions(
        c,
        {
            0xA38D75: 'push 0x518',
            0xA38D97: 'call 0xc6f680',
            0xA38DA7: 'call 0xc6f680',
            0xA38DBB: 'call 0xa1a8d0',
            0xA4CFEA: 'call 0xc6f0e0',
            0xA4CFF6: 'call 0xc6f0e0',
            0xA4CFFB: 'push 0x519',
            0xA4D020: 'call 0xc6f680',
            0xA4D030: 'call 0xc6f680',
            0xA4D044: 'call 0xa57890',
            0xA39204: 'call 0xc6f0e0',
            0xA39210: 'call 0xc6f0e0',
            0xA3924E: 'and edx, 0x10',
            0xA3927A: 'push 0x3c',
            0xA392C5: 'push 5',
            0xA39304: 'push 0x34',
            0xA39346: 'call 0x57b2b0',
            0xA3934B: 'mov edx, dword ptr [eax + 0x20]',
            0xA39354: 'call 0x5807f0',
            0xA39359: 'mov eax, dword ptr [eax + 0x20]',
            0xA39362: 'cmp ecx, dword ptr [ebp - 0x18]',
            0xA39373: 'push 1',
            0xA39397: 'push 1',
            0xA393D1: 'push 0x51',
            0xA393DB: 'mov eax, dword ptr [edx + 0xa0]',
            0xA393E1: 'call eax',
            0x686192: 'call 0x687970',
            0x68680D: 'call 0x687970',
            0x6879EA: 'call 0x57b3c0',
            0x6879FB: 'call 0x57b3e0',
            0x687A1F: 'cmp dword ptr [eax], edx',
            0x687A92: 'fld dword ptr [ecx + 0x258]',
            0x687A98: 'fstp dword ptr [eax + edx*4 + 0x28c]',
            0x687AA9: 'fstp dword ptr [eax + edx*4 + 0x28c]',
            0x687AB8: 'fstp dword ptr [edx + ecx*4 + 0x230]',
            0x68A187: 'fld dword ptr [0x107f79c]',
            0x68A18D: 'fstp dword ptr [eax + 0x258]',
            0x68A351: 'push 0x108fcbc',
            0x68A367: 'mov dword ptr [ecx + 0x288], eax',
            0x68A62F: 'fstp dword ptr [edx + ecx*4 + 0x28c]',
            0x692243: 'call 0x57b3c0',
            0x692271: 'cmp dword ptr [ecx], 0xa',
            0x6922DC: 'fld dword ptr [eax + edx*4 + 0x28c]',
            0x6922F4: 'fstp dword ptr [edx + ecx*4 + 0x28c]',
            0x69252B: 'fld dword ptr [edx + ecx*4 + 0x28c]',
            0x692532: 'fcomp qword ptr [0x111e340]',
            0x69253D: 'jne 0x6925cf',
            0x692546: 'cmp dword ptr [eax + 0x288], 0',
            0x69255C: 'call 0xc41690',
            0x692564: 'push 1',
            0x69256E: 'mov eax, dword ptr [edx + 0x24]',
            0x692571: 'call eax',
            0x6925B8: 'fld dword ptr [ecx + eax*4 + 0x28c]',
            0x6925BF: 'fsub dword ptr [ebp + 8]',
            0x6925C8: 'fstp dword ptr [eax + edx*4 + 0x28c]',
            0x692713: 'fld dword ptr [edx + ecx*4 + 0x28c]',
            0x69271A: 'fcomp qword ptr [0x111e340]',
            0x692725: 'jp 0x692757',
            0x692740: 'call 0xc41690',
            0x692748: 'push 0',
            0x692752: 'mov eax, dword ptr [edx + 0x24]',
            0x692755: 'call eax',
        },
    )
    slots(c, CHAR, {85: 0x4D4460})
    screen(c, 5, 'Game', {40: 0x685F30, 41: 0x6894B0})
    require(indexed(c, 0x686840, 81, 0x68689C) == 0x686186 and indexed(c, 0x6868F0, 81) == 0x686801, 'UI5 #81')
    require(literal(c, 0x485A87)[3] == literal(c, 0x68A187)[3] == 4, 'separate timers')
    require(
        {(op, k, fn, shape) for op, k, fn, shape in rx if op in (1304, 1305)}
        == {(1304, 'Host', 0xA4CFA0, 'b,b'), *((1305, k, 0xA391E0, 'b,b') for k in LAYERS)},
        'signal readers',
    )
    require(
        {r for r in tx if r[0] in (1304, 1305)}
        == {(1304, 0xA38D40, 832650, '→H', 'b,b'), (1305, 0xA4CFA0, 841532, '→C', 'b,b')},
        'signal writers',
    )
    witnesses(
        c,
        {
            304145: '1239) = 33',
            946682: '19)',
            946683: '32)',
            198378: '4B3310',
            185149: '19)',
            185152: '0x13u',
            185153: '0x20u',
            185157: 'if ( *(_BYTE *)(a1 + 2252) != 0 )',
            185166: '*(float *)(v9 + 2220) = _ET1;',
            185181: 'LOBYTE(v2) = (unsigned __int8)sub_A38D40(*(_DWORD ***)(a1 + 1484), *v13, v108);',
            165925: '2256) > 4.0',
            278112: '2252) = 0',
            278114: '2256) = 0',
            832652: 'v5, a2',
            832653: 'v5, a3',
            841534: 'v5, v4',
            841535: 'v5, v6',
            832804: '57B2B0',
            832805: '5807F0',
            832811: '81, v8',
            406705: '687970',
            407300: '652)',
            407302: '652)',
            407303: '560)',
            408430: '600) = 4.0',
            408456: 'vartexgroup_allyoopballoon',
            411389: '163) - a2',
        },
    )


def texture(c, sc, record):
    k = 'macro8/m3910421.bml'
    widget = string(c, 0x68A351)
    ctrl = panel(sc, k)[widget]
    image = 'macro8/alleyoop.png'
    rect = '0 0 73 44'
    require(
        ctrl.tag == 'spritevartexgroup'
        and ctrl.index == 5
        and ctrl.sources == (('source', './' + image, rect),)
        and len(ctrl.targets) == 10
        and sc.images[image] == (73, 44),
        'balloon source',
    )
    for key, (_, target) in enumerate(ctrl.targets, 1):
        require(target == rect, 'balloon rect')
        record('passing-balloon-ui', k, widget, 5, image, rect, key, target)


def report(c, sc, rx, tx, record, check):
    verify(c, rx, tx)
    direct(c, 'passing-signal-calls', CALLS, record)
    texture(c, sc, record)
    rows = []
    for k, old, t, key, dt in product((1, 2), (0, 1), (0.0, 3.75), (0, 1), (0.25, 0.5)):
        flag, elapsed, emit = toggle(k, old, t, key)
        last, end = expire(flag, elapsed, dt)
        record(
            'passing-signal',
            k,
            old,
            compact(t),
            key,
            flag,
            compact(elapsed),
            int(emit),
            flag if emit else '',
            compact(dt),
            last,
            compact(end),
        )
        if k == 1 and t == 3.75 and key:
            rows.append(row(old, flag, compact(t), compact(dt), last, compact(end)))
    for mode, same, player, value, dt in product((0, 1, 16), (0, 1), (1, 7, 10), (0, 1), (3.75, 4.0)):
        ui = display(mode)
        fields = [''] * 7
        if same and ui == 5:
            i = player - 1
            init = 4 * value
            show, hide, left = balloon(init, dt)
            fields = [i, 652 + 4 * i, 560 + 4 * i, init, show, hide, compact(left)]
        record(
            'passing-balloon',
            mode,
            same,
            ui,
            81 if same else '',
            player,
            fields[0],
            value,
            *fields[1:4],
            compact(dt),
            *fields[4:],
        )
    document(
        'signal',
        'F 鍵：角色的四秒和隊友看到的四秒',
        [
            [
                '## 先看角色欄',
                '',
                '[初值 F](passing-keys.md) 對第 24、25 格。`B2BA0A` 存 U+51，`B2CC60` 依 U+128 呼 v5(19 或 32)，`B2CCB0` 兩號都清。這裡的 F 鍵和模式欄 F=I+4740 不同。',
                '',
                '限通過[4CE300](passing-inputs.md) 進 `4B3310`、本機及狀態等門皆過的分支。v85(19) 非零先清 19、32；非 K1 往 `53DBC0`，K1 才反轉 C+2252，以 `5807F0` 的 P 首值及新旗呼 `A38D40`。注意**切換時清的是 +2220，不是 +2256**。',
                '',
                '`579A00` 初始化亦清 +2256。`484EC0` 到 `485A55` 若 +2252 非零才加 dt，存 float 後嚴格大於 4 才一起清。以下假定兩步間沒有其他寫入，原 +2256=3.75（可以是之前關掉時留下的）。',
                *table('舊旗', '切後', '切後 +2256', 'dt', '末旗', '末 +2256'),
                *rows,
                '',
                '另一個同清兩欄的點是[嘗試第 24 組](passing-special.md)，不論距離過不過。',
            ],
            [
                '## 兩個 byte 去了哪裡',
                '',
                '本機 `1304` → Host `A4CFA0` 換號 `1305` → 三層 `A391E0`。以第一個 byte 查 `57B2B0`，與 `5807F0` 的 P+32 相同才送兩個 byte 給畫面命令 81。F 含 0x10 選 60，其他非零選 52，零才選 5。這裡沒有把收到的旗寫回角色 +2252。',
                '',
                '限 UI5：兩張跳表都到 `687970`。按 **key−1** 找格，第二個 byte 非零把 G+600（`68A187` 初值 4）抄到 +652 陣列，否則清零，並清 +560 的對應格。`692200` 另有 1…10 範圍與其他提示計時的比較。只剩這格且 G+648 存在時，正值先呼圖元 v9(1)，再減 dt，若已 ≤0 同輪還呼 v9(0)。',
                '',
                '`68A351` 查 `vartexgroup_allyoopballoon`，包內 `macro8/m3910421.bml` 序 5 對 `macro8/alleyoop.png` 一個 73×44 來源和十個同尺寸目標。這不是[四個傳球鍵](passing-marks.md)的圖；也不能從氣泡亮著反推 +2252 還在。',
            ],
        ],
        check,
    )
