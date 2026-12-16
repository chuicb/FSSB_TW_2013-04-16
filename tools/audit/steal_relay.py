"""Provenance of the values carried across five copies in this client. No transport."""

from itertools import product

import court_queue as cq
import pick_relay
from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import sites
from passing_probe import hx
from pick_request import inward, outward
from steal_probe import APPLY, document
from step_relay import first

TABLES = {
    'steal-links': 'layer op slot source reader host readVA appendVA count0 count1',
    'steal-fields': pick_relay.TABLES['pick-fields'],
    'steal-origin': 'layer M136 kind P0 M104 first',
    'steal-delivery': 'F local sendVA backVA logic',
}
ACTION = cq.Action((21,), 32, 0x51B693, APPLY)
DATA = 0xA24B60, 0x994570, 0xA24DB0, 0xA50C40
NAMES = (0, 80, 84, 8, 88, 12, 20, 16)


def verify(c):
    cq.layer_call(c, ACTION)
    require(not sites(c, DATA[1], 0x5807D0), 'Practice v32')
    require(sites(c, 0xA4BE60, DATA[3]) == (0xA4C196,), 'Host 1009')
    instructions(
        c,
        {
            0xA24B95: 'push 0x3f1',
            0xA24BA0: 'call 0xc6f3e0',
            0xA24BDD: 'call 0x57b2b0',
            0xA24BEE: 'movzx eax, byte ptr [edx + 0x88]',
            0xA24BF7: 'je 0xa24c0b',
            0xA24BFF: 'mov edx, dword ptr [ecx + 0x28]',
            0xA24C02: 'cmp dword ptr [edx + 0x568], 0',
            0xA24C09: 'je 0xa24c36',
            0xA24C2E: 'call 0x5807d0',
            0xA24C33: 'mov dword ptr [ebp + 8], eax',
            0x5807DA: 'mov eax, dword ptr [eax + 0x68]',
            0xA24C36: 'cmp dword ptr [0x11b6a68], 0',
            0xA24C50: 'call 0x9a7f70',
            0xA24C69: 'call 0x9a7f70',
            0xA24D70: 'call 0xa1a8d0',
            0x9945A5: 'push 0x3f1',
            0x9945B0: 'call 0xc6f3e0',
            0x9945BC: 'cmp dword ptr [0x11b6a68], 0',
            0x9945D6: 'call 0x9a7f70',
            0x9945EF: 'call 0x9a7f70',
            0x9946F6: 'call 0xa1a8d0',
            0xA4C196: 'call 0xa50c40',
            0xA50C78: 'call 0xc6eff0',
            0xA50C8E: 'call 0xc6f3e0',
            0xA50CA3: 'cmp dword ptr [0x11b6a68], 0',
            0xA50D2F: 'call 0xa424b0',
            0xA50D56: 'call 0xa424b0',
            0xA51104: 'cmp dword ptr [0x11b6a68], 0',
            0xA51186: 'call 0x9a7f70',
            0xA511CF: 'call 0x9a7f70',
            0xA51293: 'call 0xa57890',
            0xA24DB9: 'cmp dword ptr [0x11b6a68], 0',
            0xA24E30: 'call 0xa424b0',
            0xA24E38: 'fstp dword ptr [ecx]',
            0xA24E4A: 'call 0xa424b0',
            0xA24E52: 'fstp dword ptr [ecx + 8]',
            0xA24EAE: 'movzx eax, byte ptr [ebp - 5]',
            0xA24EB2: 'mov ecx, dword ptr [ebp + 0xc]',
            0xA24EB5: 'mov dword ptr [ecx], eax',
            0xA24EB7: 'movzx edx, byte ptr [ebp - 4]',
            0xA24EBB: 'mov eax, dword ptr [ebp + 0x18]',
            0xA24EBE: 'mov dword ptr [eax], edx',
            0xA24EC0: 'movzx ecx, byte ptr [ebp - 1]',
            0xA24EC4: 'mov edx, dword ptr [ebp + 0x1c]',
            0xA24EC7: 'mov dword ptr [edx], ecx',
            0xA24EC9: 'movzx eax, byte ptr [ebp - 2]',
            0xA24ECD: 'mov ecx, dword ptr [ebp + 0x10]',
            0xA24ED0: 'mov dword ptr [ecx], eax',
            0xA24ED2: 'mov edx, dword ptr [ebp + 0x14]',
            0xA24ED5: 'mov al, byte ptr [ebp - 3]',
            0xA24ED8: 'mov byte ptr [edx], al',
            0xA24EDA: 'mov ecx, dword ptr [ebp + 0x20]',
            0xA24EDD: 'fldz',
            0xA24EDF: 'fstp dword ptr [ecx + 4]',
            0xA24EE5: 'ret 0x1c',
        },
    )
    witnesses(
        c,
        {
            824770: 'CPacketComposer::possible_ctor_or_dtor_0(v16, 1009);',
            824773: 'v14 = sub_57B2B0((_DWORD *)v15, a2);',
            824774: ' 136) == 0 || *(_DWORD *)(*(_DWORD *)(v14 + 40) + 1384) != 0 )',
            824777: '::details::UMSFreeVirtualProcessorRoot::GetExecutingProxy(v9);',
            824779: 'if ( dword_11B6A68 != 0 )',
            824781: 'v13 = sub_9A7F70(a7);',
            824782: 'v12 = sub_9A7F70(a9);',
            824787: 'sub_C6F680((int)v16, a6);',
            824797: 'sub_C6F680((int)v16, a6);',
            824801: 'sub_A1A8D0(this, v16, 1);',
            281371: 'return *((struct Concurrency::details::UMSThreadProxy **)this + 26);',
            754789: 'CPacketComposer::possible_ctor_or_dtor_0(v13, 1009);',
            754813: 'sub_A1A8D0(this, v13, 1);',
            841117: 'case 1009:',
            841118: 'sub_A50C40(dword_11B607C, a1);',
            842937: 'CPacketComposer::possible_ctor_or_dtor_0(v21, v2);',
            842946: 'sub_C6F0E0(a2, &v23);',
            842950: '*(float *)v16 = sub_A424B0(v14[0]);',
            842952: '*(float *)&v17 = sub_A424B0(v13);',
            842964: '*(float *)&v16[1] = 0.0;',
            843037: 'sub_C6F680((int)v21, v23);',
            843049: 'sub_C6F680((int)v21, v23);',
            843053: 'sub_A57890((_DWORD **)this, v21, 1);',
            824828: '*a7 = sub_A424B0(v9[0]);',
            824829: 'a7[2] = sub_A424B0(v8);',
            824841: '*a2 = v10;',
            824842: '*a5 = v11;',
            824843: '*a6 = v14;',
            824844: '*a3 = v13;',
            824845: 'result = v12;',
            824846: '*a4 = v12;',
            824847: 'a7[1] = 0.0;',
        },
    )


def report(c, rx, tx, record, check):
    verify(c)
    w, p, r, h, _, queued = cq.endpoints(c, 1009, ACTION, rx, tx)
    require((w, p, r, h) == DATA, 'v32')
    labels = {**pick_relay.LABELS, 8: '對象鍵', 88: '結果'}
    rows = table('編號', '欄', '建立', 'Host 局部', '讀回', '分量', 'Q+', '存放行')
    sizes = []
    for on in (0, 1):
        sub, n = pick_relay.compare_fields(
            c, 1009, DATA, on, queued[0][0], NAMES, labels, 'steal-fields', record
        )
        rows.extend(sub)
        sizes.append(n)
    links = table('層', 'v32', 'Host', 'v63 讀回', '追加')
    for layer, fn, (_, read, append) in zip(cq.LAYERS, (w, w, p), queued, strict=True):
        record('steal-links', layer, 1009, 32, hx(fn), hx(r), hx(h), hx(read), hx(append), *sizes)
        links.append(row(layer, *map(hx, (fn, h, read, append))))
    for layer, manager, kind, local in product(cq.LAYERS, (0, 1), (0, 1), (2, 7)):
        record(
            'steal-origin',
            layer,
            manager,
            kind,
            7,
            local,
            first(layer == 'GamePractice', manager, kind, 7, local),
        )
    for f, local in product((0, 1, 16, 64, 128), (0, 1)):
        go = outward(f, local=local)
        back, logic = inward(f, local)
        record('steal-delivery', f, local, hx(go), hx(back), logic)
    document(
        'relay',
        '21 交的七個值，回來後各在 Q 哪裡？',
        [
            [
                '## L.v32 對應 1009',
                '',
                '沿[64 處呼叫](steal-calls.md)和[原有的收送索引](../peer.md)，比對各層虛表、C 實參和 PE。`A4C196` 是此客戶端內 [Host](steal-host.md) 的呼叫點。',
                *links,
                '',
                'Game 及 GamePlayGround 查到角色後，僅 M+136 非零且 C+1384 零才保留首鍵；其餘 `A24C2E → 5807D0` 取 M+104。Practice 用原鍵。這是第一欄，不動第四欄。`steal-origin` 用 P 鍵 7 分開列。',
                '',
                '`A1A8D0` 和 `A57890` 的路要[另判](pick-request.md)。`steal-delivery` 限前段未攔，分列去向及若已在 Host 的回程；F=0 不設另旗時兩段都不是這台直接分派的分支。後文把兩次交付當條件，沒有以本機迴圈代替網路。',
            ],
            [
                '## 五處依次核對',
                '',
                '五個 byte 和兩個座標分量。`steal-fields` 列 6A68 兩支，下面示 float 支。X/Z 取**提案者**，兩處 Y 另補 0。Q 首為 L+1024，號只寫一 byte。',
                *rows,
                '',
                'Q+88 不是 `1013` 的第四值；這裡是第五值，可能已經在 Host 改過。表的局部名與位置相同不代表數字沒變。參見[層分流及取出](steal-pop.md)。',
            ],
        ],
        check,
    )
