"""Don't conflate a close try, the two characters' optional byte updates, and the layer's v91."""

from itertools import product

from client import BASE, instructions, require, row, table
from court_queue import LAYERS
from creation_ui import witnesses
from opening_probe import slot
from opening_toss import permitted
from passing_probe import CHAR, hx, indexed, slots
from passing_selection import relation
from steal_apply import action
from steal_probe import document

TABLES = {
    'steal-effects': 'no value when self1 other1 counters flag4 C591 R592 v91 hit438E30 call5DEF40 UI11 UI3',
    'steal-release': 'F replay key104 first31 second31 for7 selected try54',
    'steal-local': 'layer F fn54 fn91 add10324 call7032',
}


def assists(a, own, other, stats, hint, *, event=False):
    """own and other include 5813C0/581170. Both characters are kind 1 here. At event assume 21:3 still."""
    if event:
        require(a.name == '延取', 'only at 21:3')
        return int(own and stats), 0, int(own), None, None, 1, 1
    take = a.name == '取'
    changed = a.strips or take
    token = None
    if changed and hint:
        if other:
            token = 16 if take else 17
        elif own:
            token = 24 if take else 25
    return (
        int(changed and own and stats),
        int(a.other is not None and other and stats),
        int(take and own),
        token,
        20 if changed and hint else None,
        int(take),
        int(take),
    )


def release(mode, replay, local, actor, players):
    for key, (group, no) in players:
        _, skip = relation(mode, replay, False, False, actor == key, local == key)
        if not skip and group == 31 and no in (12, 13, 14):
            return key
    return None


def verify(c):
    slots(c, CHAR, {44: 0x47C9C0})
    require(indexed(c, 0x52D794, c.pe[0x52D7AC - BASE + 14]) == 0x52D6A7, '52D4A0 case 21')
    instructions(
        c,
        {
            0x51E939: 'cmp dword ptr [0x11b6aec], 0',
            0x51E940: 'je 0x51e97f',
            0x51E942: 'call 0x549960',
            0x51E953: 'mov eax, dword ptr [edx + 0xe20]',
            0x51E95F: 'cmp dword ptr [ebp - 0x20e0], 0',
            0x51E966: 'je 0x51e97f',
            0x51E968: 'call 0x549960',
            0x51E979: 'mov edx, dword ptr [ecx + 4]',
            0x51E97C: 'mov dword ptr [ebp - 0x18], edx',
            0x51ED1F: 'call 0x5813c0',
            0x51ED29: 'je 0x51ed77',
            0x51ED31: 'cmp dword ptr [eax + 0x568], 1',
            0x51ED38: 'jne 0x51ed77',
            0x51ED54: 'mov eax, dword ptr [edx + 0x16c]',
            0x51ED5A: 'call eax',
            0x51ED5C: 'cmp dword ptr [ebp - 0x18], 0',
            0x51ED60: 'je 0x51ed77',
            0x51ED65: 'mov dl, byte ptr [ecx + 0x24f]',
            0x51ED6B: 'add dl, 1',
            0x51ED71: 'mov byte ptr [eax + 0x24f], dl',
            0x51ED77: 'call 0x549ca0',
            0x51ED91: 'cmp dword ptr [ebp - 0x20fc], 0',
            0x51ED98: 'je 0x51edef',
            0x51EDA1: 'call 0x581170',
            0x51EDAB: 'je 0x51edbd',
            0x51EDAD: 'push 0x10',
            0x51EDB6: 'call 0x438e30',
            0x51EDBB: 'jmp 0x51ede1',
            0x51EDC7: 'call 0x5813c0',
            0x51EDD1: 'je 0x51ede1',
            0x51EDD3: 'push 0x18',
            0x51EDDC: 'call 0x438e30',
            0x51EDE1: 'push 0x14',
            0x51EDEA: 'call 0x5def40',
            0x51F0E5: 'call 0x549ca0',
            0x51F0F6: 'mov edx, dword ptr [ecx + 4]',
            0x51F0FF: 'cmp dword ptr [ebp - 0x2130], 0',
            0x51F106: 'je 0x51f15d',
            0x51F10F: 'call 0x581170',
            0x51F119: 'je 0x51f12b',
            0x51F11B: 'push 0x11',
            0x51F124: 'call 0x438e30',
            0x51F129: 'jmp 0x51f14f',
            0x51F135: 'call 0x5813c0',
            0x51F13F: 'je 0x51f14f',
            0x51F141: 'push 0x19',
            0x51F14A: 'call 0x438e30',
            0x51F14F: 'push 0x14',
            0x51F158: 'call 0x5def40',
            0x51F38A: 'call 0x5813c0',
            0x51F394: 'je 0x51f3c0',
            0x51F39C: 'cmp dword ptr [eax + 0x568], 1',
            0x51F3A3: 'jne 0x51f3c0',
            0x51F3A5: 'cmp dword ptr [ebp - 0x18], 0',
            0x51F3A9: 'je 0x51f3c0',
            0x51F3AE: 'mov dl, byte ptr [ecx + 0x24f]',
            0x51F3B4: 'add dl, 1',
            0x51F3BA: 'mov byte ptr [eax + 0x24f], dl',
            0x51F872: 'cmp dword ptr [0x11b6aec], 0',
            0x51F879: 'je 0x51f8e6',
            0x51F87B: 'call 0x549960',
            0x51F886: 'mov edx, dword ptr [ecx + 0xe20]',
            0x51F88F: 'cmp dword ptr [ebp - 0x2c], 0',
            0x51F893: 'je 0x51f8e6',
            0x51F8A7: 'mov ecx, dword ptr [eax + 4]',
            0x51F8B4: 'call 0x5813c0',
            0x51F8BE: 'je 0x51f8e6',
            0x51F8C3: 'cmp dword ptr [ecx + 0x568], 1',
            0x51F8CA: 'jne 0x51f8e6',
            0x51F8CC: 'cmp dword ptr [ebp - 0x1c], 0',
            0x51F8D0: 'je 0x51f8e6',
            0x51F8D5: 'mov al, byte ptr [edx + 0x250]',
            0x51F8DB: 'add al, 1',
            0x51F8E0: 'mov byte ptr [ecx + 0x250], al',
            0x533936: 'mov eax, dword ptr [edx + 0x16c]',
            0x53393C: 'call eax',
            0x533958: 'mov edx, dword ptr [ecx + 0xe20]',
            0x53396B: 'je 0x5339aa',
            0x53398E: 'je 0x5339aa',
            0x533996: 'mov al, byte ptr [edx + 0x24f]',
            0x5339A4: 'mov byte ptr [ecx + 0x24f], al',
            0x5339BD: 'call 0x52d4a0',
            0x5339D5: 'call 0x4d6650',
            0x52D4DB: 'sub eax, 7',
            0x52D4E4: 'cmp dword ptr [ebp - 0x2028], 0xe',
            0x52D4F7: 'movzx edx, byte ptr [ecx + 0x52d7ac]',
            0x52D4FE: 'jmp dword ptr [edx*4 + 0x52d794]',
            0x52D6A7: 'push 0',
            0x52D6A9: 'push 2',
            0x52D6AB: 'push 6',
            0x52D6B3: 'call 0x49b2a0',
            0x52D6C4: 'cmp dword ptr [eax + 0x20], 0',
            0x52D6C8: 'jne 0x52d6dd',
            0x52D6CC: 'push 1',
            0x52D6CE: 'push 3',
            0x52D6D6: 'call 0x49b2a0',
            0x52D6DF: 'push 2',
            0x52D6E1: 'push 3',
            0x52D6E9: 'call 0x49b2a0',
            0x52D6EE: 'mov dword ptr [ebp - 0x200c], 2',
            0x52D771: 'push 0xb',
            0x52D77B: 'mov eax, dword ptr [edx + 0xa0]',
            0x52D781: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x51EC57: 'call 0x53b030',
            0x51EC63: 'je 0x51ed08',
            0x51EC80: 'mov eax, dword ptr [edx + 0x8c]',
            0x51EC96: 'mov eax, dword ptr [edx + 0xb0]',
            0x51ECA7: 'mov edx, dword ptr [ecx]',
            0x51ECA9: 'push edx',
            0x51ECD3: 'push 0x13',
            0x51ECD5: 'push 1',
            0x51ED00: 'mov eax, dword ptr [edx + 0xd8]',
            0x51EF1C: 'call 0x53b030',
            0x51EF2E: 'je 0x51efe0',
            0x51EF4F: 'mov eax, dword ptr [edx + 0x8c]',
            0x51EF6B: 'mov eax, dword ptr [edx + 0xb0]',
            0x51EF7F: 'mov edx, dword ptr [ecx]',
            0x51EF81: 'push edx',
            0x51EFAB: 'push 0x13',
            0x51EFAD: 'push 1',
            0x51EFD8: 'mov eax, dword ptr [edx + 0xd8]',
            0x53B070: 'call 0x57b3c0',
            0x53B081: 'call 0x57b3e0',
            0x53B08D: 'je 0x53b0f4',
            0x53B0A0: 'call 0x581500',
            0x53B0AA: 'je 0x53b0ae',
            0x53B0AC: 'jmp 0x53b07a',
            0x53B0B4: 'mov eax, dword ptr [edx + 0x5dc]',
            0x53B0BD: 'cmp dword ptr [ebp - 0x1c], 0x1f',
            0x53B0C1: 'jne 0x53b0f2',
            0x53B0C9: 'mov al, byte ptr [edx + 0x5e5]',
            0x53B0D6: 'cmp ecx, 0xc',
            0x53B0D9: 'je 0x53b0ed',
            0x53B0DF: 'cmp edx, 0xd',
            0x53B0E2: 'je 0x53b0ed',
            0x53B0E8: 'cmp eax, 0xe',
            0x53B0EB: 'jne 0x53b0f2',
            0x53B0F0: 'jmp 0x53b0f6',
            0x53B0F2: 'jmp 0x53b07a',
            0xA1C5A5: 'push 0x40a',
            0xA1C63E: 'call 0x5807d0',
            0xA1C79E: 'call 0xa1a8d0',
            0x991835: 'push 0x40a',
            0x9919A4: 'call 0xa1a8d0',
            0xA2C738: 'add ecx, 0x1278',
            0xA2C744: 'cmp dword ptr [edx + 0xc], 0',
            0xA2C748: 'je 0xa2c761',
            0xA2C74D: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA2C751: 'je 0xa2c761',
            0xA2C756: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA2C75D: 'je 0xa2c761',
            0xA2C75F: 'jmp 0xa2c7d8',
            0xA2C79F: 'push 0x1b78',
            0xA2C7A4: 'call 0xc6e600',
            0xA2C7AF: 'cmp dword ptr [ebp - 0xc], 0',
            0xA2C7B3: 'jne 0xa2c7be',
            0xA2C7B5: 'cmp dword ptr [ebp - 0x2014], 0',
            0xA2C7BC: 'je 0xa2c7d8',
            0xA2C7C6: 'push 0x1b78',
            0xA2C7CB: 'push 0x7d76',
            0xA2C7D0: 'call 0xc6e650',
            0x9A7C63: 'mov cx, word ptr [eax + 0x2854]',
            0x9A7C6A: 'add cx, 1',
            0x9A7C74: 'mov word ptr [edx + 0x2854], cx',
            0x9A7CB2: 'cmp dword ptr [edx + 0xc], 0x80',
            0x9A7CF9: 'push 0x1b78',
            0x9A7CFE: 'call 0xc6e600',
            0x9A7D2A: 'call 0xc6e650',
        },
    )
    witnesses(
        c,
        {
            232147: 'if ( dword_11B6AEC != 0 && *(_DWORD *)(sub_549960() + 3616) != 0 )',
            232148: 'v56 = *(_DWORD *)(sub_549960() + 4);',
            232198: 'v54 = sub_53B030((_DWORD **)this);',
            232208: '19,',
            232213: '*v54);',
            232216: 'if ( sub_5813C0((int)v58, this) && *(_DWORD *)(this + 1384) == 1 )',
            232218: '(**(_DWORD **)(this + 1484) + 364))(*(_DWORD *)(this + 1484));',
            232220: '++*(_BYTE *)(v56 + 591);',
            232222: 'if ( *(_DWORD *)(sub_549CA0() + 4) != 0 )',
            232224: 'if ( sub_581170((int)v58, v57) )',
            232227: 'sub_438E30(v10, 16);',
            232229: 'else if ( sub_5813C0((int)v58, this) )',
            232232: 'sub_438E30(v11, 24);',
            232235: 'sub_5DEF40(v12, 20);',
            232252: 'v43 = sub_53B030((_DWORD **)this);',
            232262: '19,',
            232267: '*v43);',
            232285: 'if ( *(_DWORD *)(sub_549CA0() + 4) != 0 )',
            232290: 'sub_438E30(v15, 17);',
            232295: 'sub_438E30(v16, 25);',
            232298: 'sub_5DEF40(v17, 20);',
            232352: '(int)v58, this) && *(_DWORD *)(this + 1384) == 1 && v56 != 0 )',
            232353: '++*(_BYTE *)(v56 + 591);',
            232500: 'if ( dword_11B6AEC != 0 && *(_DWORD *)(sub_549960() + 3616) != 0 )',
            232503: 'if ( sub_5813C0(v10, (int)this) && *(this + 346) == 1 && v6 != 0 )',
            232504: '++*(_BYTE *)(v6 + 592);',
            238627: 'case 21:',
            238628: 'sub_49B2A0((_DWORD *)this, 6, 2, 0);',
            238629: 'if ( *(_DWORD *)(*(_DWORD *)(this + 1256) + 32) != 0 )',
            238630: 'sub_49B2A0((_DWORD *)this, 3, 2, 0);',
            238632: 'sub_49B2A0((_DWORD *)this, 3, 1, 0);',
            238633: 'Src = 2;',
            238640: ')(*(_DWORD *)v9 + 160))(v9, 11, v7, (char *)&v8 - (char *)v7);',
            241781: 'if ( sub_5813C0(v268, a1) && *(_DWORD *)(a1 + 1384) == 1 )',
            241784: '+ 364))(*(_DWORD *)(a1 + 1484));',
            241790: '++*(_BYTE *)(v265 + 591);',
            241793: 'sub_52D4A0(a1, *(_DWORD *)(a1 + 1500));',
            245024: 'if ( !sub_581500((int)v6, *(this + 314), i) && *(_DWORD *)(i[10] + 1500) == 31 )',
            245027: 'if ( v3 == 12 || v3 == 13 || v3 == 14 )',
            820990: 'CPacketComposer::possible_ctor_or_dtor_0(v17, 1034);',
            753652: 'CPacketComposer::possible_ctor_or_dtor_0(v14, 1034);',
            827670: ', *(_DWORD *)(v5 + 12) == 16) || *(_DWORD *)(v5 + 12) == 128 )',
            827674: 'result = sub_C6E600(7032, 0, v3);',
            827677: 'return sub_C6E650(32118, 7032, v6, v4);',
            761638: '++*(_WORD *)(this + 10324);',
            761640: 'if ( *(_DWORD *)(result + 4740) == 128 )',
            761644: 'result = sub_C6E600(7032, 0, v2);',
            761647: 'return sub_C6E650(32118, 7032, v4, v3);',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('號、值', '時機', '+591', '+592', 'L.v91', '438E30', '5DEF40', 'UI 11', 'UI 3')
    for (n, v, event), (own, other, stats, hint) in product(
        ((1, 0, 0), (1, 1, 0), (1, 2, 0), (3, 1, 0), (3, 1, 1), (9, 6, 0), (4, 0, 0)), product((0, 1), repeat=4)
    ):
        out = assists(action(n, v), own, other, stats, hint, event=event)
        when = 'StealIn' if event else '套用'
        record('steal-effects', n, v, when, own, other, stats, hint, *out)
        if own and not other and stats and hint:
            rows.append(row(f'{n}、{v}', when, *[x or '—' for x in out]))
    for layer in LAYERS:
        practice = layer == 'GamePractice'
        a, b = (0x991800, 0x9A7C40) if practice else (0xA1C570, 0xA2C6F0)
        slot(c, layer, 54, a)
        slot(c, layer, 91, b)
        for f in (0, 1, 16, 64, 128):
            record(
                'steal-local',
                layer,
                f,
                hx(a),
                hx(b),
                int(practice),
                int(f == 128 if practice else f in (0, 16, 128)),
            )
    for f, replay, local, x, y in product((0, 1, 16, 128), (0, 1), (7, 8), (6, 11, 12, 14), (12, 13, 15)):
        key = release(f, replay, local, 7, ((8, (31, x)), (3, (31, y))))
        active = permitted(f, replay, 2, 1, 1, 0, local == 7)
        record('steal-release', f, replay, local, x, y, int(active), key, int(key is not None))
    document(
        'effects',
        '加一次 +591 就是拿到了嗎？',
        [
            [
                '## 本機看 7',
                '',
                'C 是 7、R 是對方，kind 都是 1，`5813C0(C)` 真、`581170(R)` 假。計次條件 `11B6AEC`、`549960()+3616` 及 +4 指標皆有；另設 `549CA0()+4` 非零。UI 兩欄是 `C+1408` 所指物件 v40 的代號，記有無呼叫，不猜畫面。',
                *rows,
                '',
                '* [套用](steal-apply.md)時，立即取、撥、延撥都可以把 +591 加 1；延取是[事件](steal-event.md)才有。**L.v91 不等同 +591**，這四路只有取的兩路有它。',
                '* `51F750` 給 R 的 +592 要 R 也通過本機與 kind 門，不是無條件加。`438E30` 先問 R 再問 C；若兩人都合，先中的是 16/17，不疊 24/25。`steal-effects` 以兩個獨立讀值作條件對照。',
                '* `52D4A0(21)` 交 `49B2A0(6,2,0)`，P+32 零另交 `(3,1,0)`、非零 `(3,2,0)`，末交 UI 11（隊、2）；兩個取的分支也各有另一次 UI 3。',
            ],
            [
                '## 兩個層呼叫',
                '',
                '1. `steal-local`：v91 在 Game 與 PlayGround 為 `A2C6F0`，F=0/16/128 見 `C6E600` 帶 7032；Practice 為 `9A7C40`，先加 L+10324 的 word，F=128 才見同常數。是否還有 `C6E650` 看輸出，不當成正式統計。',
                '2. `51EC57 / 51EF1C → 53B030`：立即取及撥（含延撥）另找第一個 `581500` 假、31:12/13/14 的人。找到才交 L.v54（1034），帶 1:19、其 v35/v44 和鍵。搜尋當下的組號很要緊，立即取已叫過 `51F750`，撥還沒。`steal-release` 獨立假設輪到 8、3；本人本機門僅供對照，並非此搜尋條件。`581500` 的比對鍵見[傳球](passing-selection.md)。',
            ],
        ],
        check,
    )
