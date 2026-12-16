"""L+76's 3 and 6 are Render commands. Separate those from the similarly named D notices."""

import re
from itertools import product

import audio
from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import census, string
from passing_probe import hx, indexed, ins, slots
from pick_probe import document
from step_render import D

TABLES = {
    'pick-cues': 'site no team cmd arg appendVA',
    'pick-sounds': 'K flag6C74 busy cmd arg handler v1 key callVA removed',
    'pick-handles': 'index Cline key loadVA putVA path found format dataBytes',
    'pick-turnover': 'cmd arg K keyVA key callVA node ordinal track target format bytes',
}
# Caught from the action reply and caught from the animation are two independent sources.
PAIR = {('4E1AF0', 0): 0x4E2641, ('4E1AF0', 1): 0x4E2654, ('BallIn', 0): 0x530016, ('BallIn', 1): 0x530029}


def sound(k, muted, busy, cmd, arg):
    """If Render 1's v1 is 5E2520. Return local destinations, not a playback prediction."""
    require((cmd, arg) in ((3, 1), (3, 2), (6, 8)), 'pickup sound')
    if muted:
        return None, None, None
    if cmd == 3:
        key, pc = {
            (False, 1): (43, 0x5E3526),
            (False, 2): (44, 0x5E35A5),
            (True, 1): (54, 0x5E3500),
            (True, 2): (56, 0x5E357F),
        }[k == 1, arg]
        return 0x5E33C0, key, pc
    if k != 1:
        return 0x5E40B0, 'cv_turnover', 0x5E444B
    if busy:
        return 0x5E4D40, None, None
    return 0x5E4D40, 'st_cv_turnover', 0x5E5107


def verify(c):
    slots(c, 0x1086FF8, {1: 0x5E2520})
    for base, cond, entry in (
        (0x5E2668, 3, 0x5E2585),
        (0x5E2668, 6, 0x5E2609),
        (0x5E389C, 1, 0x5E34B1),
        (0x5E389C, 2, 0x5E3530),
        (0x5E4900, 8, 0x5E43FA),
        (0x5E5B9C, 8, 0x5E50B6),
    ):
        require(indexed(c, base, cond) == entry, 'Render 1 switch')
    instructions(
        c,
        {
            0x4E1ED1: 'push 8',
            0x4E1ED3: 'push 6',
            0x4E1EDB: 'call 0x49b2a0',
            0x4E1EE4: 'push 8',
            0x4E1EE6: 'push 6',
            0x4E1EEE: 'call 0x49b2a0',
            0x4E2637: 'push 1',
            0x4E2639: 'push 3',
            0x4E2641: 'call 0x49b2a0',
            0x4E264A: 'push 2',
            0x4E264C: 'push 3',
            0x4E2654: 'call 0x49b2a0',
            0x53000C: 'push 1',
            0x53000E: 'push 3',
            0x530016: 'call 0x49b2a0',
            0x53001F: 'push 2',
            0x530021: 'push 3',
            0x530029: 'call 0x49b2a0',
            0x49B2DE: 'mov dword ptr [ebp - 0x24], 0',
            0x49B2EC: 'mov eax, dword ptr [ebp + 8]',
            0x49B2EF: 'mov dword ptr [ebp - 0x20], eax',
            0x49B2F2: 'mov ecx, dword ptr [ebp + 0xc]',
            0x49B2F5: 'mov dword ptr [ebp - 0x1c], ecx',
            0x49B2F8: 'lea edx, [ebp - 0x24]',
            0x49B2FF: 'mov ecx, dword ptr [eax + 0x5cc]',
            0x49B305: 'add ecx, 0x4c',
            0x49B308: 'call 0x549b00',
            0x549BEB: 'call 0x54bb00',
            0x549C05: 'mov dword ptr [ecx + 0x10], eax',
            0x54BB0E: 'call 0x54bfa0',
            0x54BFE6: 'mov dword ptr [edx], ecx',
            0x54BFEE: 'mov ecx, dword ptr [eax + 4]',
            0x54BFF1: 'mov dword ptr [edx + 4], ecx',
            0x54BFFA: 'mov ecx, dword ptr [eax + 8]',
            0x54BFFD: 'mov dword ptr [edx + 8], ecx',
            0x9A7E78: 'sub ecx, 1',
            0x9A7E84: 'mov dword ptr [edx + 0x10], eax',
        },
    )
    instructions(
        c,
        {
            0xA17A1E: 'push 1',
            0xA17A2E: 'mov eax, dword ptr [edx + 0x1c]',
            0xA17A31: 'call eax',
            0xA17A3E: 'cmp dword ptr [ecx + 0x5c], 0',
            0xA17A5A: 'add ecx, 0x4c',
            0xA17A5D: 'call 0x9a7d90',
            0xA17A69: 'cmp dword ptr [0x11b6c74], 0',
            0xA17A70: 'jne 0xa17ae5',
            0xA17A7E: 'push 4',
            0xA17A83: 'call 0x9a7ff0',
            0xA17A88: 'add eax, 8',
            0xA17A93: 'call 0xfe0cc4',
            0xA17AA1: 'add ecx, 4',
            0xA17AAD: 'call 0x9a7ff0',
            0xA17AC4: 'sub edx, eax',
            0xA17AC6: 'push edx',
            0xA17ACD: 'push ecx',
            0xA17AD4: 'mov eax, dword ptr [edx + 4]',
            0xA17AD7: 'push eax',
            0xA17AE0: 'mov eax, dword ptr [edx + 4]',
            0xA17AE3: 'call eax',
            0xA17AEE: 'call 0x9a7df0',
            0xA17AFA: 'jmp 0xa17a36',
            0x98D61B: 'push 1',
            0x98D62B: 'mov eax, dword ptr [edx + 0x1c]',
            0x98D62E: 'call eax',
            0x98D63B: 'cmp dword ptr [ecx + 0x5c], 0',
            0x98D657: 'add ecx, 0x4c',
            0x98D65A: 'call 0x9a7d90',
            0x98D666: 'cmp dword ptr [0x11b6c74], 0',
            0x98D66D: 'jne 0x98d6e2',
            0x98D67B: 'push 4',
            0x98D680: 'call 0x9a7ff0',
            0x98D685: 'add eax, 8',
            0x98D690: 'call 0xfe0cc4',
            0x98D69E: 'add ecx, 4',
            0x98D6AA: 'call 0x9a7ff0',
            0x98D6D1: 'mov eax, dword ptr [edx + 4]',
            0x98D6DD: 'mov eax, dword ptr [edx + 4]',
            0x98D6E0: 'call eax',
            0x98D6EB: 'call 0x9a7df0',
            0x98D6F7: 'jmp 0x98d633',
        },
    )
    instructions(
        c,
        {
            0x5E12D5: 'mov dword ptr [ecx], 0x1086ff8',
            0x5E252F: 'cmp dword ptr [ebp - 0x20], 6',
            0x5E253C: 'jmp dword ptr [ecx*4 + 0x5e2668]',
            0x5E2591: 'call 0x5e33c0',
            0x5E2622: 'mov edx, dword ptr [ecx + 0x1298]',
            0x5E262B: 'cmp dword ptr [ebp - 0x18], 1',
            0x5E262F: 'je 0x5e263d',
            0x5E2634: 'mov dword ptr [eax + 0x2c], 0x5e40b0',
            0x5E2640: 'mov dword ptr [ecx + 0x2c], 0x5e4d40',
            0x5E265C: 'call dword ptr [ebp - 8]',
            0x5E33F4: 'push 4',
            0x5E33FE: 'call 0xfe0cc4',
            0x5E3418: 'cmp dword ptr [ebp - 0x88], 0xf',
            0x5E342B: 'jmp dword ptr [edx*4 + 0x5e389c]',
            0x5E34D0: 'mov edx, dword ptr [ecx + 0x1298]',
            0x5E34D9: 'cmp dword ptr [ebp - 0x28], 1',
            0x5E34DD: 'jne 0x5e3507',
            0x5E34DF: 'push 0',
            0x5E34E1: 'push 0x36',
            0x5E3500: 'call 0x55f230',
            0x5E3507: 'push 0',
            0x5E3509: 'push 0x2b',
            0x5E3526: 'call 0x55f230',
            0x5E354F: 'mov edx, dword ptr [ecx + 0x1298]',
            0x5E3558: 'cmp dword ptr [ebp - 0x30], 1',
            0x5E355C: 'jne 0x5e3586',
            0x5E355E: 'push 0',
            0x5E3560: 'push 0x38',
            0x5E357F: 'call 0x55f230',
            0x5E3586: 'push 0',
            0x5E3588: 'push 0x2c',
            0x5E35A5: 'call 0x55f230',
            0x5E40E4: 'push 4',
            0x5E40EE: 'call 0xfe0cc4',
            0x5E4108: 'cmp dword ptr [ebp - 0x294], 0x15',
            0x5E411B: 'jmp dword ptr [edx*4 + 0x5e4900]',
            0x5E43FA: 'push 0',
            0x5E43FC: 'push 0',
            0x5E4406: 'push 0x1087398',
            0x5E440B: 'call 0x42ff80',
            0x5E444B: 'call 0x560270',
            0x5E4D74: 'push 4',
            0x5E4D7E: 'call 0xfe0cc4',
            0x5E4DAA: 'call 0x561450',
            0x5E4DB4: 'je 0x5e4dbb',
            0x5E4DB6: 'jmp 0x5e5b8a',
            0x5E4DC4: 'cmp dword ptr [ebp - 0x478], 0x24',
            0x5E4DD7: 'jmp dword ptr [eax*4 + 0x5e5b9c]',
            0x5E50B6: 'push 0',
            0x5E50B8: 'push 0',
            0x5E50C2: 'push 0x108766c',
            0x5E50C7: 'call 0x42ff80',
            0x5E5107: 'call 0x560270',
            0x561476: 'mov edx, dword ptr [ecx + 0x1298]',
            0x56147F: 'cmp dword ptr [ebp - 0x20], 1',
            0x561528: 'call dword ptr [0x106d984]',
            0x56152E: 'cmp eax, 3',
            0x561533: 'mov byte ptr [ebp - 1], 1',
            0x5602AE: 'movzx ecx, byte ptr [eax + 0x230]',
            0x5602F3: 'call 0x561e00',
            0x56038A: 'cmp dword ptr [ebp + 0x24], 0',
            0x560399: 'call 0xaeaa00',
            0x5603A0: 'div dword ptr [ebp - 0xdc]',
            0x5603A6: 'mov dword ptr [ebp + 0x24], edx',
            0x560484: 'add ecx, 0x1f4',
            0x56048A: 'call 0x5627a0',
            0x560506: 'call dword ptr [0x106d97c]',
        },
    )
    slots(c, D, {25: 0x91B7D0})
    require((string(c, 0x91BD11), string(c, 0x91C810)) == ('SnCatch', 'SnDiving'), 'D sound events')
    instructions(
        c,
        {
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B83B: 'je 0x91e230',
            0x91BD11: 'push 0x10a9e50',
            0x91BD32: 'cmp edx, dword ptr [ecx]',
            0x91BD46: 'je 0x91bdf9',
            0x91BD52: 'cmp dword ptr [edx + 0x1ae0], 7',
            0x91BD59: 'jne 0x91bdc0',
            0x91BD68: 'cmp ecx, 0xa',
            0x91BD7A: 'cmp eax, 0xb',
            0x91BDC6: 'cmp dword ptr [ecx + 0x1af0], 0',
            0x91BDCD: 'je 0x91bdf9',
            0x91BDCF: 'push 0',
            0x91BDD1: 'push 8',
            0x91BDF4: 'call 0x55f230',
            0x91C810: 'push 0x10a9da4',
            0x91C831: 'cmp edx, dword ptr [ecx]',
            0x91C845: 'je 0x91c876',
            0x91C847: 'push 0',
            0x91C849: 'push 0x1f',
            0x91C86C: 'call 0x55f230',
            0x55F23C: 'movzx ecx, byte ptr [eax + 0x230]',
            0x55F26C: 'push 1',
            0x55F275: 'add ecx, 0x1e4',
            0x55F27B: 'call 0x562340',
            0x55F283: 'call dword ptr [0x106d97c]',
            0x562350: 'call 0x563c90',
            0x56239B: 'mov dword ptr [ebp - 0x14], 0',
            0x5623AD: 'mov dword ptr [ebp - 0x10], ecx',
            0x5623B3: 'mov dword ptr [ebp - 0xc], edx',
            0x5623BD: 'call 0x569f30',
            0x5623CE: 'call 0x5676a0',
            0x5623DC: 'add eax, 0x10',
            0x55C074: 'mov dword ptr [ebp - 0x4ac], 0x19',
            0x55C08B: 'add ecx, 0x1e4',
            0x55C091: 'call 0x562290',
            0x55C096: 'mov dword ptr [eax], 0',
        },
    )
    witnesses(
        c,
        {
            174378: 'a2',
            174379: 'a3',
            174380: '76)',
            253257: '+ 4',
            253258: '+ 8',
            819106: '9A7FF0',
            819109: '+ 4)',
            819111: '+ 4)',
            819115: '9A7DF0',
            752191: '9A7FF0',
            752194: '+ 4)',
            752196: '+ 4)',
            752200: '9A7DF0',
            333085: '5E33C0',
            333098: '5E4D40',
            333100: '5E40B0',
            333622: '43, 0',
            333638: '44, 0',
            333632: '56, 0',
            333702: '54, 0',
            334248: 'cv_turnover',
            334832: 'st_cv_turnover',
            264383: 'AIL_quick_status',
            263830: 'AEAA00',
            263860: 'AIL_quick_play',
            699391: '1724',
            699396: '8, 0',
            699687: '31, 0',
            264907: '= 0',
            261838: '= 25;',
            261839: '= 0;',
        },
    )


def handles(c, sc, record):
    """All 562290 sites: 53 fixed-stride loads and a distinct null entry. Key order is not numeric."""
    sites = [0x55B679 + i * 49 for i in range(53)]
    census(c, {0x562290: (*sites, 0x55C091)})
    paths = {25: None}
    for i, pc in enumerate(sites):
        a = 261679 + 3 * i
        _, op, z = ins(c, pc, -8)
        offset = 0x3D8 + 4 * i
        m = re.fullmatch(rf'dword ptr \[ebp - {offset:#x}\], (\w+)', z)
        require(op == 'mov' and m, hx(pc))
        key = int(m[1], 0)
        reg = ins(c, pc, -3)[2]
        path = string(c, pc - 32).replace('\\', '/').lower()
        instructions(
            c,
            {
                pc - 27: 'call dword ptr [0x106d9a0]',
                pc - 21: 'mov esi, eax',
                pc - 19: f'lea {reg}, [ebp - {offset:#x}]',
                pc - 13: f'push {reg}',
                pc - 6: 'add ecx, 0x1e4',
                pc + 5: 'mov dword ptr [eax], esi',
            },
        )
        witnesses(c, {a: f'v{353 - i} = {key};', a + 1: 'AIL_quick_load', a + 2: f'&v{353 - i})'})
        require(path.rsplit('/', 1)[1] in c.lines[a + 1].lower() and key not in paths, 'sound key')
        paths[key] = path
        info = sc.audio_files.get(path)
        record(
            'pick-handles',
            i,
            a,
            key,
            hx(pc - 27),
            hx(pc + 5),
            path,
            int(bool(info)),
            info.container if info else '',
            info.data_bytes if info else None,
        )
    record('pick-handles', 53, 261838, 25, None, '55C096', None, None, None, None)
    require(set(paths) == set(range(54)), 'integer sound map keys')
    return paths


def report(c, sc, record, check):
    verify(c)
    paths = handles(c, sc, record)
    for (event, team), pc in PAIR.items():
        record('pick-cues', event, 4, team, 3, team + 1, hx(pc))
    for target in ('4E1EDB', '4E1EEE'):
        record('pick-cues', '4E1AF0', None, None, 6, 8, target)
    albums = {}
    for k, base, n, want in ((2, 0x5E4406, 19, 2), (1, 0x5E50C2, 832, 12)):
        _, album, pc = sound(k, False, False, 6, 8)
        require(album == string(c, base), 'turnover name')
        refs = [t for t in audio.references(sc) if t.source == audio.SOUND and t.album == album]
        require(len(refs) == want and {v.node for v in refs} == {n}, album)
        for t in refs:
            info = sc.audio_files[t.target]
            record(
                'pick-turnover',
                6,
                8,
                k,
                hx(base),
                album,
                hx(pc),
                n,
                t.ordinal,
                t.track,
                t.target,
                info.container,
                info.data_bytes,
            )
        albums[album] = f'節點 {n}，{len(refs)} 筆'
    rows = table('K', '命令', '值', '處理', '呼叫', '鍵', '這批資源')
    for k, g, busy, (cmd, arg) in product((0, 1, 2), range(2), range(2), ((3, 1), (3, 2), (6, 8))):
        fn, key, pc = sound(k, g, busy, cmd, arg)
        record('pick-sounds', k, g, busy, cmd, arg, hx(fn), 1 if fn else None, key, hx(pc), 1)
        if k and not g and not busy:
            rows.append(
                row(k, cmd, arg, hx(fn), hx(pc), key, albums.get(key) or paths.get(key) or '無載入對應')
            )
    document(
        'render',
        'L+76 是聲音的路，不是把球排給誰',
        [
            [
                '## 排入時不呼 55F230',
                '',
                '`49B2A0` 將 0、兩個引數排在首三個 DWORD。`49B308 → 549B00 → 54BB00 → 54BFA0` 複製至 L+76 的列。`A179A0`／`98D560` 先查資源 v7 鍵 1；L+92 非零時，**元素 +4** 是命令，**+8** 抄 4 B 作參數。`11B6C74` 非零略過交付，但也 `9A7DF0` 移出。',
                '',
                '* 開始取 L+76 **早於**[動作列 L+28](pick-pop.md)。若排音效發生在同一 v14 的 L+28 段，就不會倒回前面的迴圈。不是 L+128=2/4 就永遠沒聲音。',
                '* [套用號 4](pick-apply.md) 的 3 和[收到 BallIn](pick-events.md) 的 3 都以 P+32 零給 1，非零給 2。不共用一個呼叫點，兩處都到就能排兩筆。6、8 來自另一個看**舊角色 3**的條件。',
            ],
            [
                '## 以 Render 1 的 5E2520 解這三組值',
                '',
                '限[該表](opening-render.md)且可送出，K=0 這幾格同 2；K=1 下表先給 `561450` 回零。',
                *rows,
                '',
                '1. 3 走 `5E33C0 → 55F230`。`pick-handles` 重新核對 `5597A0` 的 **54** 處 `562290`：53 個載入，鍵 25 另寫空。43、44 的檔在；54、56 在此批 **0…53** 以外。`55F27B` 查的是 `562340`，無鍵有填零路徑。沒從相鄰編號補檔，也不推斷一定能否聽見。',
                '2. 6 在 K=1 先查 `561450`；看到 `AIL_quick_status` 回 3 可略過整段。兩種 8 交給 `560270` 的是**字串鍵**；`pick-turnover` 列出 [sound.bml](audio.md) 兩節點的 14 筆，`cv_turnover` 是 01、03 而非連號。可到 `%筆數`、+500 查找和 `AIL_quick_play`，不預測抽到哪個。',
                '3. `D.v25` [另有事件路](step-bounce.md)。`91C810` 的 `SnDiving` 給 31 → `sound/diving_01.wav`。`91BD11` 的 `SnCatch` 在 D+6880=23 時不是那個組 7 特例，還要 **D+6896 非零** 才給 8 → `sound/catch_01.wav`。這個值來自 [J+20](pick-history.md)，不是此列 +8，更不是 C 收到 `CatchIn`。',
            ],
        ],
        check,
    )
    return paths
