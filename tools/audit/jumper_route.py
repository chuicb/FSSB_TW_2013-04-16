"""Reviewed branch choices, decoded successors and complete call lists for the two 11:3 paths."""

from client import instructions, require, row, table
from creation_ui import witnesses
from jumper_probe import APPLY, CHOOSE, document
from opening_probe import string
from passing_probe import CHAR, hx, slots
from releases import classes, mapping

TABLES = {
    'jumper-branches': 'local fn step pc op to take next',
    'jumper-calls': 'local fn step pc operand',
    'jumper-setup': 'C2244match local found21 consumedOther before1360 a9 B1360beforeChoose getOrigin recheck select lookup send1007 armed',
}


def follow(code, start, stop, taken):
    """Follow fallthrough and direct jumps only. Calls return to the next instruction. No execution."""
    positions = {p: i for i, (p, _, _) in enumerate(code)}
    pending = set(taken)
    seen = set()
    pc = start
    while pc != stop:
        require(pc not in seen and pc in positions, f'unexpected path at {pc:X}')
        seen.add(pc)
        i = positions[pc]
        _, op, arg = code[i]
        require(i + 1 < len(code) and op not in ('ret', 'int3'), f'early stop {pc:X}')
        nxt = code[i + 1][0]
        if op.startswith('j'):
            require(arg.startswith('0x'), f'not a direct branch at {pc:X}')
            if op == 'jmp' or pc in pending:
                nxt = int(arg, 0)
                pending.discard(pc)
        yield pc, op, arg, nxt
        pc = nxt
    require(not pending, 'unused path choices')


def choices(local, found):
    # kind 1, K=2, 6049=1, C+2244 != own key. All 5813C0 queries agree.
    apply = {0x4E30A6, 0x4E30CA, 0x4E319C, 0x4E322A, 0x4E3345, 0x4E3477}
    choose = {0x49BE94, 0x49D003}
    if not found:
        apply.add(0x4E36AA)
    if local:
        apply.add(0x4E2F27)
        choose.update((0x49C346, 0x49C502, 0x49C82E, 0x49C9BE, 0x49CB9F, 0x49CEB4))
    else:
        choose.update((0x49BE71, 0x49C333, 0x49D6BD))
    return apply, choose


def routes(c, local, found=True):
    a, b = choices(local, found)
    first = tuple(follow(c.asm(APPLY), APPLY, 0x4E373C, a))
    second = tuple(follow(c.asm(CHOOSE), CHOOSE, 0x49D7D7, b))
    expected1 = [0x4E2E99, 0x4E2EC0, 0x4E2F1D, 0x4E3080, 0x4E30C1, 0x4E34D8, 0x4E3632, 0x4E365D, 0x4E36A1]
    if found:
        expected1.extend([0x4E36C7, 0x4E36EC])
    expected1.extend([0x4E36F7, 0x4E371D, 0x4E372A])
    expected2 = [0x49BE0D, 0x49BE3A, 0x49BE67]
    if local:
        expected2.append(0x49BE7F)
    expected2.extend([0x49C064, 0x49C095, 0x49C0CD, 0x49C0E8, 0x49C111, 0x49C166, 0x49C19B, 0x49C1E3, 0x49C329])
    if local:
        expected2.extend([0x49CE98, 0x49CEAA, 0x49CF59, 0x49CF71, 0x49CFED, 0x49CFF1])
    expected2.extend([0x49D5AD, 0x49D5B1, 0x49D5CE, 0x49D6A7, 0x49D6B3])
    if local:
        expected2.append(0x49D7A8)
    expected2.append(0x49D7BD)
    for code, expected in [(first, expected1), (second, expected2)]:
        require([p for p, op, _, _ in code if op == 'call'] == expected, '11:3 calls')
    return first, second


def verify(c, motions):
    slots(c, CHAR, {32: 0x47C750, 40: 0x47CCC0, 76: 0x53D100, 78: 0x534ED0})
    require(3 not in mapping(c) and classes(c, motions)[3] == 0, '11:3 pairing and class')
    require(all('[ebp + 0x1c]' not in arg for _, _, arg in c.asm(APPLY)), 'a7 read')
    instructions(
        c,
        {
            0x4BEF13: 'push 0',
            0x4BEF15: 'push 0',
            0x4BEF17: 'push 0',
            0x4BEF19: 'push 0',
            0x4BEF1B: 'push 0',
            0x4BEF1D: 'push 0',
            0x4BEF2B: 'add ecx, 0x164',
            0x4BEF4C: 'call 0x53b400',
            0x4BEF52: 'fstp dword ptr [esp]',
            0x4BEF5B: 'add edx, 0x4bc',
            0x4E2ED1: 'mov eax, dword ptr [edx + 0x5dc]',
            0x4E2ED7: 'mov dword ptr [ecx + 0x5d8], eax',
            0x4E2EE9: 'mov al, byte ptr [edx + 0x5e5]',
            0x4E2EEF: 'mov byte ptr [ecx + 0x5e4], al',
            0x4E2EFE: 'mov dword ptr [ecx + 0x5f4], edx',
            0x4E2F0D: 'mov byte ptr [eax + 0x5f8], cl',
            0x4E2F1D: 'call 0x5813c0',
            0x4E2F27: 'jne 0x4e2f7d',
            0x4E2F38: 'mov dword ptr [edx + 0x550], eax',
            0x4E2F4D: 'mov dword ptr [edx + 0x554], eax',
            0x4E2F62: 'mov dword ptr [edx + 0x558], eax',
            0x4E2F77: 'mov dword ptr [edx + 0x55c], eax',
            0x4E2F83: 'mov byte ptr [ecx + 0x70e], 1',
            0x4E2F90: 'add edx, 0x4bc',
            0x4E2FB6: 'mov dword ptr [edx + 0x54c], eax',
            0x4E2FC8: 'mov byte ptr [edx + 0x538], 1',
            0x4E2FDB: 'mov byte ptr [ecx + 0x53b], 0',
            0x4E2FEE: 'mov byte ptr [eax + 0x53d], 0',
            0x4E3001: 'mov byte ptr [edx + 0x53c], 1',
            0x4E3014: 'mov byte ptr [ecx + 0x543], 0',
            0x4E302A: 'mov dword ptr [eax + 0x548], ecx',
            0x4E306C: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E3080: 'call 0x53ec20',
            0x4E309E: 'mov eax, dword ptr [edx + 0x8c4]',
            0x4E30A4: 'cmp eax, dword ptr [ecx]',
            0x4E34D8: 'call 0x53ec20',
            0x4E362C: 'mov edx, dword ptr [eax + 0xa0]',
            0x4E363A: 'fstp dword ptr [eax + 0x428]',
            0x4E365D: 'call 0xb3bac0',
            0x4E3668: 'add ecx, 0x448',
            0x4E367E: 'cmp dword ptr [ebp + 8], 0xb',
            0x4E3688: 'cmp ecx, 3',
            0x4E369B: 'mov edx, dword ptr [eax + 0x130]',
            0x4E36A1: 'call edx',
            0x4E36DE: 'push 0',
            0x4E36E0: 'push 0',
            0x4E36E2: 'push 4',
            0x4E36E4: 'push 0x15',
            0x4E36EC: 'call 0x51e890',
            0x4E36F7: 'call 0x53a3d0',
            0x4E371D: 'call 0x52cf00',
            0x4E3722: 'push 0',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x53A3DC: 'fstp dword ptr [eax + 0x6bc]',
            0x53A3E7: 'fstp dword ptr [ecx + 0x6c0]',
            0x53A405: 'mov byte ptr [ecx + 0x6c9], 0',
            0x53A40F: 'mov byte ptr [edx + 0x6ca], 0',
            0x53A42F: 'fstp dword ptr [edx + 0x724]',
            0x52CF50: 'mov dword ptr [eax + 0x5d8], edx',
            0x52CF62: 'mov byte ptr [eax + 0x5e4], dl',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
        },
    )
    instructions(
        c,
        {
            0x49BE12: 'movzx ecx, byte ptr [0x11b6049]',
            0x49BE48: 'mov ecx, dword ptr [eax + 0x1298]',
            0x49BE54: 'cmp dword ptr [ebp - 0x134], 2',
            0x49BE67: 'call 0x5813c0',
            0x49BE7F: 'call 0xa37cd0',
            0xA37D05: 'push 0x19d4',
            0xA37D2B: 'call 0xa1a8d0',
            0x49BE8D: 'cmp dword ptr [ebp - 0x238], 0',
            0x49C05E: 'mov edx, dword ptr [eax + 0x80]',
            0x49C064: 'call edx',
            0x49C089: 'cmp dword ptr [eax + 0x568], 1',
            0x49C0BA: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x49C0CD: 'call 0x53ec60',
            0x53EC20: 'push ebp',
            0x53EC38: 'call 0x43e160',
            0x53EC40: 'cmp eax, -1',
            0x53EC84: 'call 0x43e160',
            0x53EC8C: 'cmp eax, -1',
            0x49C166: 'call 0x534dc0',
            0x49C16D: 'mov dword ptr [ebp - 0xac], ecx',
            0x49C176: 'mov dword ptr [ebp - 0xa8], edx',
            0x49C17F: 'mov dword ptr [ebp - 0xa4], eax',
            0x49C1E3: 'call 0x534cf0',
            0x49C1E8: 'fstp dword ptr [ebp - 0x5c]',
            0x49C329: 'call 0x5813c0',
            0x49C333: 'je 0x49cff6',
            0x49C33F: 'cmp dword ptr [eax + 0x5f4], 0xc',
            0x49C4E8: 'cmp eax, 0x80',
            0x49C4FC: 'cmp edx, 0x81',
            0x49C814: 'cmp eax, 0xbb',
            0x49C828: 'cmp edx, 0xbc',
            0x49C976: 'cmp eax, 0x73',
            0x49C988: 'cmp edx, 0x74',
            0x49C99A: 'cmp ecx, 0x75',
            0x49C9AC: 'cmp eax, 0x76',
            0x49C9B7: 'cmp dword ptr [ecx + 0x5f4], 0xc',
            0x49CB98: 'cmp dword ptr [ecx + 0x5f4], 0xc',
            0x49CE98: 'call 0x53ee00',
            0x53EE20: 'call 0x43e000',
            0x53EE2B: 'cmp dword ptr [ebp - 4], 4',
            0x53EE31: 'cmp dword ptr [ebp - 4], 5',
            0x49CEAA: 'call 0x53ece0',
            0x53ECFD: 'cmp edx, 0x35',
            0x53ED0C: 'cmp ecx, 0x37',
            0x53ED1B: 'cmp eax, 0x40',
            0x49CEB4: 'je 0x49cf53',
            0x49CF59: 'call 0x53f300',
            0x49CF71: 'call 0x540830',
            0x49CF83: 'mov edx, dword ptr [ecx + 0x550]',
            0x49CF8F: 'mov ecx, dword ptr [ebp - 0xac]',
            0x49CF97: 'mov edx, dword ptr [ebp - 0xa8]',
            0x49CFA0: 'mov ecx, dword ptr [ebp - 0xa4]',
            0x49CFB5: 'add eax, 0x558',
            0x49CFC7: 'add edx, 0x554',
            0x49CFEA: 'mov eax, dword ptr [edx + 0x48]',
            0x49CFF1: 'call 0x553d10',
            0x49CFFC: 'cmp dword ptr [ecx + 0x568], 0',
            0x49D003: 'jne 0x49d557',
            0x49D563: 'mov eax, dword ptr [edx + 0x558]',
            0x49D576: 'mov eax, dword ptr [edx + 0x550]',
            0x49D589: 'mov eax, dword ptr [edx + 0x554]',
            0x49D5AA: 'mov eax, dword ptr [edx + 0x48]',
            0x49D5B1: 'call 0x5542e0',
            0x49D5C2: 'mov dword ptr [edx + 0x518], eax',
            0x49D6A1: 'mov eax, dword ptr [edx + 0x138]',
            0x49D6B3: 'call 0x5813c0',
            0x49D7A5: 'mov eax, dword ptr [edx + 0x70]',
            0x49D7A8: 'call eax',
            0x49D7BD: 'call 0x5493e0',
        },
    )
    witnesses(
        c,
        {
            207374: 'if ( !sub_5813C0((int)v72, this) )',
            207376: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) = a9;',
            207379: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1372) = a12;',
            207385: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1356) = a8;',
            207391: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1352) = a13;',
            207396: '*(_BYTE *)(this + 2024) = 0;',
            207505: 'if ( a2 == 11 && a3 == 3 )',
            207511: 'sub_51E890(*(_DWORD *)(v63 + 40), 21, 4, 0, 0, *v19, v19[1], v19[2]);',
            207514: 'sub_53A3D0(this);',
            207516: 'sub_49BDC0((_DWORD *)this, 0);',
            207517: '*(_BYTE *)(this + 1737) = 1;',
            174770: 'if ( byte_11B6049 != 0 )',
            174773: 'if ( *(_DWORD *)(result + 4760) == 2 )',
            174777: 'result = (int)sub_A37CD0((_DWORD **)*(this + 371));',
            174846: 'his, v98, *(this + 381), *((_BYTE *)this + 1528), *v82, *v83);',
            174853: 'v121 = sub_534CF0(this, *(this + 381), *((_BYTE *)this + 1528), *v81);',
            174856: 'if ( sub_5813C0((int)v130, (int)this) )',
            175026: 'if ( !sub_53EE00((int)this) && !sub_53ECE0((int)this) )',
            174969: 'sub_53F300((int)this);',
            174978: 'sub_553D10(v16, v23, v29, v35, v41, v48, v56, v64);',
            175039: 'if ( *(this + 346) == 0 )',
            175147: 'his + 372) + 1304) = sub_5542E0(v18, v66, v67, SLODWORD(v68));',
            175162: 'if ( sub_5813C0((int)v130, (int)this) )',
            832158: 'CPacketComposer::possible_ctor_or_dtor_0(v3, 6612);',
        },
    )
    require(
        [string(c, p) for p in (0x49C0DD, 0x49C106, 0x49C190)] == ['ShootOut', 'ORIGIN', 'ShootOut'],
        'shot queries',
    )


def report(c, motions, record, check):
    verify(c, motions)
    rows = []
    for local in (1, 0):
        for found in (1, 0):
            a, b = routes(c, local, found)
            executed = {p for p, *_ in (*a, *b)}
            record(
                'jumper-setup',
                0,
                local,
                found,
                int(0x4E36EC in executed),
                10000,
                0,
                0 if 0x4E2F38 in executed else 10000,
                *(int(p in executed) for p in (0x49C166, 0x49CF59, 0x49CFF1, 0x49D5B1, 0x49D7A8, 0x4E3735)),
            )
            if not found:
                continue
            for fn, code in [(APPLY, a), (CHOOSE, b)]:
                calls = []
                for i, (p, op, arg, nxt) in enumerate(code, 1):
                    if op.startswith('j'):
                        dest = int(arg, 0)
                        record(
                            'jumper-branches', local, hx(fn), i, hx(p), op, hx(dest), int(dest == nxt), hx(nxt)
                        )
                    if op == 'call':
                        record('jumper-calls', local, hx(fn), i, hx(p), arg)
                        calls.append(hx(p))
                rows.append(row(local, hx(fn), len(code), len(calls), ' '.join(calls)))
    document(
        'route',
        '到 11:3 先斷抄、先選解，還是先播？',
        [
            [
                '## 兩段 PE 的分路',
                '',
                '用 `5813C0` 各次結果一致、C+1384=1、K=2、6049=1、C+2244≠自己鍵。local=1 是 2 在本機，0 是[別人接到 1007](jumper-relay.md)之後。`jumper-setup` 固定原 B+1360=10000、a9=0 作欄位示例。',
                '',
                '1. `4BEF13` 起連壓六個 0。`53B400` 已改朝向，回值在 a7；本函式未見讀 `[ebp+1C]`。接 `4E2E80(11,3,C+1212 三值,a7,0,…,0)`。先存舊組號到 +1496/+1508，預定組號到 +1524/+1528。**非 local** 才抄 a9…12 到 B+1360…1372。',
                '2. 置 +1806，寫位置；a8/a13 到 B+1356/+1352，置 +1336/+1340，清 +1339/+1341/+1347。C+2024 清。11:3 沒配對也不在朝向例外，用 v40 再寫 C+1064，`B3BAC0` 寫 +1096 起。',
                '3. `4E36A1` 有[首個 21:3](steal-pop.md)才到 `4E36EC`。有無都繼續 `53A3D0` 清秒和旗、`52CF00` 正式改 11:3、`49BDC0(0)`。**回來才置 C+1737**。這一步還沒把球改 3。',
                '',
                '由函式入口依下表假設逐指令走，遇 call 只記點，接下一指令。分支和落點見 `jumper-branches`，呼叫操作數見 `jumper-calls`。每段 step 含普通指令，前一段至 4E3735 含，後一段至 ret 前，不是整個程序的執行紀錄。表內給找到 7；另驗找不到就少兩個 call。',
                *table('local', '函式', '指令', '呼叫', '呼叫點（依次）'),
                *rows,
            ],
            [
                '## 反編譯的 LABEL_95 不能當作唯一呼叫點',
                '',
                '* local 先有 `49BE7F` 構造 [6612](restarts.md)。兩邊均 v32 同步，`49C166` 查 **ORIGIN**，`49C1E3` 查時間。`43E160(3)` 回 −1；`43E000(3)` 的類別 0，故 `53EE00` 假，`53ECE0` 的 53/55/64 也不符。',
                '* local 避開 128/129、187/188、115…118 和另組 12。C 把 `53F300 → 540830 → 553D10` 合到 L174969；PE 是 **49CF59 → 49CF71 → 49CFF1**，不是 49CAF1 那份。`49BDC0` 內六處直接 `4C8F20` 在這條路徑都不經過，但 `53F300` 可以[再抽](jumper-draw.md)。非 local 從 `49C333` 跳到 `49CFF6`，不重選。',
                '* kind 1 在 `49D003` 直接往 `49D557`，不經特殊模式改序號。都會 `49D5B1` 依三欄查解，寫 B+1304。**先** v78 [邏輯播放](jumper-play.md)，local 才 v28，**最後** `49D7BD` 交 J。',
            ],
        ],
        check,
    )
