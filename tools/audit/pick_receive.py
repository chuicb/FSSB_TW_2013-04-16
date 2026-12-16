"""Three independent observables in v63: a UI call, a side update, and an append."""

from itertools import product

from client import instructions, require, row, table
from court_queue import LAYERS
from creation_ui import witnesses
from opening_probe import sites
from passing_probe import hx, slots
from pick_probe import document

TABLES = {
    'pick-receive': 'layer F op same fourth interface command target shiftVA arg appendVA',
    'pick-side': 'prior948 prior952 oldTeam newTeam changed L952 L948',
    'pick-signal': 'K arg I4821 changed blocked flag604C flag6054 permit call917FF0 set936 set604C write6054 call6625',
}
# Pairs of UI resource key / v40, then the queue site for each id.
READERS = {
    'Game': (0xA25300, 5, 0x685F30, 0xA25C4B, 0xA25CAC),
    'GamePlayGround': (0x979E30, 60, 0x933F60, 0x97A400, 0x97A461),
    'GamePractice': (0x989D30, 52, 0x937D00, 0x98A39B, 0x98A3FC),
}


def effects(layer, f, op, same, fourth):
    require(layer in LAYERS and op in (1013, 1041), 'group 23 reader')
    _, ui, _, put, quick = READERS[layer]
    if op == 1041:
        return None, None, None, quick
    if not fourth:
        return None, None, None, put
    pc, arg = {
        'Game': (0xA25C31, 1013),
        'GamePlayGround': (0x97A3E6, -1),
        'GamePractice': (0x98A365, 1013) if f == 128 else (0x98A381, -1),
    }[layer]
    return None if same else ui, pc, arg, put


def side(prior, team, old, new):
    """On A17310's main path with an argument other than 1017. None means the old lookup failed."""
    if old is None:
        return team == -1, new if team == -1 else team
    return (team if prior == 1017 else old) != new, new


def signal(k, arg, enabled, change, blocked, flag, prev, permit):
    """K=1/2 only, local player exists. Return writes and calls, NOT the destination's behavior."""
    require(k in (1, 2) and arg in (1009, 1013, -1), 'side effect example')
    face = k == 1 and change
    set936 = arg in (1009, 1013) and enabled
    write6054 = k == 2 and set936
    write604c = write6054 and not blocked and (change or not flag and prev == 1017)
    return tuple(map(int, (face, set936, write604c, write6054, write604c and permit)))


def verify(c):
    for layer, (fn, _, handler, append, second) in READERS.items():
        slots(c, c.vt['CInterfaceLayer_' + layer], {40: handler})
        for dest, put in ((0xA1B970, append), (0xA1BCA0, second)):
            (start,) = sites(c, fn, dest)
            require(not any(start < s < put for s in sites(c, fn, 0x581290)), layer)
    instructions(
        c,
        {
            0xA25B6B: 'call 0xa1b970',
            0xA25B82: 'mov eax, dword ptr [ecx + 0x504]',
            0xA25B88: 'cmp eax, dword ptr [edx + 0x400]',
            0xA25B8E: 'je 0xa25c0a',
            0xA25B96: 'cmp dword ptr [ecx + 0x458], 0',
            0xA25B9D: 'je 0xa25c0a',
            0xA25BC4: 'push 5',
            0xA25BDF: 'mov dword ptr [ebp - 0x6060], 0xffffffff',
            0xA25BE9: 'push 4',
            0xA25BF2: 'push 3',
            0xA25C02: 'mov edx, dword ptr [eax + 0xa0]',
            0xA25C08: 'call edx',
            0xA25C10: 'cmp dword ptr [eax + 0x458], 0',
            0xA25C17: 'je 0xa25c36',
            0xA25C19: 'push 0x3f5',
            0xA25C24: 'mov edx, dword ptr [ecx + 0x400]',
            0xA25C31: 'call 0xa17310',
            0xA25C3C: 'add eax, 0x400',
            0xA25C48: 'add ecx, 0x1c',
            0xA25C4B: 'call 0x549600',
            0xA25C92: 'call 0xa1bca0',
            0xA25CAC: 'call 0x549600',
        },
    )
    instructions(
        c,
        {
            0x97A332: 'call 0xa1b970',
            0x97A349: 'mov edx, dword ptr [eax + 0x504]',
            0x97A34F: 'cmp edx, dword ptr [ecx + 0x400]',
            0x97A355: 'je 0x97a3c2',
            0x97A35D: 'cmp dword ptr [eax + 0x458], 0',
            0x97A364: 'je 0x97a3c2',
            0x97A38B: 'push 0x3c',
            0x97A3A3: 'mov dword ptr [ebp - 0x44], 0xffffffff',
            0x97A3AA: 'push 4',
            0x97A3B0: 'push 3',
            0x97A3BA: 'mov edx, dword ptr [eax + 0xa0]',
            0x97A3C0: 'call edx',
            0x97A3C8: 'cmp dword ptr [eax + 0x458], 0',
            0x97A3CF: 'je 0x97a3eb',
            0x97A3D1: 'push -1',
            0x97A3E6: 'call 0xa17310',
            0x97A3FD: 'add ecx, 0x1c',
            0x97A400: 'call 0x549600',
            0x97A447: 'call 0xa1bca0',
            0x97A461: 'call 0x549600',
            0x98A277: 'call 0xa1b970',
            0x98A28E: 'mov edx, dword ptr [eax + 0x504]',
            0x98A294: 'cmp edx, dword ptr [ecx + 0x400]',
            0x98A29A: 'je 0x98a307',
            0x98A2A2: 'cmp dword ptr [eax + 0x458], 0',
            0x98A2A9: 'je 0x98a307',
            0x98A2D0: 'push 0x34',
            0x98A2E8: 'mov dword ptr [ebp - 0x44], 0xffffffff',
            0x98A2EF: 'push 4',
            0x98A2F5: 'push 3',
            0x98A2FF: 'mov edx, dword ptr [eax + 0xa0]',
            0x98A305: 'call edx',
            0x98A30D: 'cmp dword ptr [eax + 0x458], 0',
            0x98A314: 'je 0x98a386',
            0x98A341: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x98A34B: 'jne 0x98a36c',
            0x98A34D: 'push 0x3f5',
            0x98A365: 'call 0xa17310',
            0x98A36C: 'push -1',
            0x98A381: 'call 0xa17310',
            0x98A398: 'add ecx, 0x1c',
            0x98A39B: 'call 0x549600',
            0x98A3E2: 'call 0xa1bca0',
            0x98A3FC: 'call 0x549600',
        },
    )
    instructions(
        c,
        {
            0xA17344: 'movzx eax, byte ptr [edx + 0x348]',
            0xA1734D: 'je 0xa17354',
            0xA17373: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA1737C: 'cmp dword ptr [ebp - 0x38], 0',
            0xA17380: 'jne 0xa173bb',
            0xA17382: 'cmp dword ptr [ebp + 0xc], -1',
            0xA1738E: 'cmp dword ptr [ecx + 0xc], 0x10',
            0xA173B1: 'call 0x578400',
            0xA173E9: 'call 0x57b2b0',
            0xA173F1: 'cmp dword ptr [ebp - 0x24], 0',
            0xA173FA: 'call 0x5807f0',
            0xA1741D: 'add ecx, 0x710',
            0xA1743D: 'mov ecx, dword ptr [eax + 0x504]',
            0xA17447: 'call 0x57b2b0',
            0xA1747B: 'push 1',
            0xA17480: 'call 0x554450',
            0xA1748C: 'call 0x554450',
            0xA17494: 'add ecx, 0x164',
            0xA1749D: 'mov dword ptr [ecx], edx',
            0xA174A2: 'mov dword ptr [ecx + 4], eax',
            0xA174A8: 'mov dword ptr [ecx + 8], edx',
            0xA174AB: 'mov byte ptr [ebp - 0x19], 0',
            0xA174AF: 'cmp dword ptr [ebp - 0x10], 0',
            0xA174B8: 'cmp dword ptr [eax + 0x3b4], 0x3f9',
            0xA174C2: 'jne 0xa174db',
            0xA174CA: 'mov eax, dword ptr [ecx + 0x3b8]',
            0xA174D0: 'cmp eax, dword ptr [edx + 0x20]',
            0xA174D5: 'mov byte ptr [ebp - 0x19], 1',
            0xA174E4: 'cmp eax, dword ptr [edx + 0x20]',
            0xA174E9: 'mov byte ptr [ebp - 0x19], 1',
            0xA174F2: 'cmp dword ptr [ecx + 0x3b8], -1',
            0xA174FB: 'cmp dword ptr [ebp + 0xc], 0x3f9',
            0xA1750D: 'mov dword ptr [edx + 0x3b8], ecx',
            0xA17513: 'mov byte ptr [ebp - 0x19], 1',
            0xA17517: 'cmp dword ptr [ebp + 0xc], 0x3f9',
            0xA17520: 'cmp dword ptr [ebp - 0x10], 0',
            0xA1752F: 'mov dword ptr [edx + 0x3b8], ecx',
            0xA1753B: 'mov dword ptr [edx + 0x3b4], eax',
            0xA17569: 'cmp dword ptr [ebp - 0x44], 1',
            0xA1756D: 'jne 0xa176c0',
            0xA17576: 'call 0x5807f0',
            0xA1758A: 'je 0xa175b5',
            0xA1759E: 'cmp eax, dword ptr [edx + 0x20]',
            0xA175B0: 'call 0x917ff0',
            0xA175C7: 'cmp dword ptr [ebp + 0xc], 0x3f5',
            0xA175CE: 'je 0xa175f4',
            0xA17627: 'movzx edx, byte ptr [ecx + 0x12d5]',
            0xA1763A: 'mov byte ptr [eax + 0x3a8], 1',
            0xA176D2: 'cmp dword ptr [ebp + 0xc], 0x3f5',
            0xA176D9: 'je 0xa176fa',
            0xA17719: 'movzx edx, byte ptr [ecx + 0x12d5]',
            0xA17722: 'jne 0xa17729',
            0xA17729: 'cmp dword ptr [ebp + 0xc], 0x3f9',
            0xA1773D: 'je 0xa1777e',
            0xA17742: 'movzx edx, byte ptr [ecx + 0x344]',
            0xA1774B: 'jne 0xa17779',
            0xA1774D: 'mov dword ptr [0x11b604c], 2',
            0xA17757: 'call 0xa577f0',
            0xA17766: 'movzx edx, byte ptr [ecx + 0x36f]',
            0xA17774: 'call 0xa37d60',
            0xA1777E: 'cmp dword ptr [0x11b604c], 0',
            0xA17791: 'je 0xa177cf',
            0xA177CF: 'cmp dword ptr [0x11b6054], 0x3f9',
            0xA177D9: 'jne 0xa17815',
            0xA177DE: 'movzx ecx, byte ptr [eax + 0x344]',
            0xA177E7: 'jne 0xa17815',
            0xA177E9: 'mov dword ptr [0x11b604c], 2',
            0xA177F3: 'call 0xa577f0',
            0xA17802: 'movzx ecx, byte ptr [eax + 0x36f]',
            0xA17810: 'call 0xa37d60',
            0xA17818: 'mov byte ptr [edx + 0x3a8], 1',
            0xA17822: 'mov dword ptr [0x11b6054], eax',
            0xA37D95: 'push 0x19e1',
            0xA37DA0: 'call 0xc6f3e0',
            0xA37DBB: 'call 0xa1a8d0',
        },
    )
    witnesses(
        c,
        {
            825338: '1284',
            825343: ', 3, &',
            825346: '1013',
            825347: '549600',
            825625: '549600',
            744593: '-1',
            744594: '549600',
            744919: '549600',
            751044: '1013',
            751046: '-1',
            751048: '549600',
            751376: '549600',
            818714: '840',
            818727: '1808',
            818730: '1284',
            818736: '356',
            818743: '952',
            818745: '32',
            818747: '-1',
            818754: '948',
            818759: '917FF0',
            818765: '4821',
            818767: '936',
            818781: '1013',
            818789: '836',
            818792: '879',
            818796: '1017',
            818802: '936',
            818804: '11B6054',
            832171: '6625',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('層', 'F', '介面鍵', 'v40', '轉側呼叫', '參數', '排 L+28')
    for layer, f, (op, x), same in product(LAYERS, (0, 128), ((1013, 0), (1013, 1), (1041, None)), range(2)):
        ui, pc, a, put = effects(layer, f, op, same, x)
        target = READERS[layer][2] if ui else None
        record('pick-receive', layer, f, op, same, x, ui, 3 if ui else '', hx(target), hx(pc), a, hx(put))
        if ui and (not f or layer == 'GamePractice'):
            rows.append(row(layer, f, ui, hx(target), hx(pc), a, hx(put)))
    changes = table('舊 +948', '舊 +952', '舊鍵的隊', '本次隊', '判不同', '新 +952')
    for prior, team, old, new in product((1013, 1017), (-1, 0, 1), (None, 0, 1), (0, 1)):
        differ, stored = side(prior, team, old, new)
        record('pick-side', prior, team, old, new, int(differ), stored, 1013)
        if new == 0 and team != 1 and old != 0:
            changes.append(row(prior, team, old if old is not None else '查無', new, int(differ), stored))
    for conditions in product((1, 2), (1013, -1), range(2), range(2), range(2), (0, 2), (1013, 1017), range(2)):
        record('pick-signal', *conditions, *signal(*conditions))
    document(
        'receive',
        '同鍵也會轉側，零也會排入，兩者都不代表取得',
        [
            [
                '## v63 的三件事',
                '',
                '只看[讀到 1013](pick-relay.md) 後的直線段。下表是 **Q+88 非零且 B+1284 ≠ Q+0**。v40 一律交本機命令 3、一個 −1、長度 4。',
                *rows,
                '',
                '1. 僅將鍵改為相等，就不發這個 3，仍呼 `A17310`。Game 的 UI5 在[一般表](passing-hud.md)可以隱藏數字；未把同一效果推給另兩張表。',
                '2. **第四值為 0**：兩項都略過，仍排。這裡沒看到 [1003](passing-filter.md) 那道 `581290`。1041 在三層都是 `A1BCA0` 後直接排。',
                '3. `549600` 複製的是 Q，[v14 取列](pick-pop.md)才會到角色。上表不是寫持球鍵的時間。',
            ],
            [
                '## A17310 的判斷用的是舊球員',
                '',
                'L+840 非零略過。K=0 不走下述主支。否則以新鍵找人，缺時另試 `5807F0`；這裡限能取得人。`A1741D` 取該 C+1808 起三值，`A17494` 放入 L+356 起；同時 `A1743D` 以**當時 B+1284** 查舊人。',
                '',
                '對參數 1013 或 −1，有舊人時，若先前 L+948=1017，以 +952 代替舊人的隊別，再和新隊別比。無舊人則看 +952 是否 −1。`A1753B` 寫 L+948 為這次參數。鍵不同不必然換隊，鍵相同也未必判同。',
                *changes,
            ],
            [
                '## 限 UI 標記與附帶通知',
                '',
                '以下限本機玩家可取到，`pick-signal` 的 permit 是 `A577F0` 或 L+879 非零。',
                '',
                '* K=1：判不同可到本機 D 的 `917FF0`，傳是否和新鍵同隊。參數 1013 且 I+4821 開才另寫 L+936=1。',
                '* K=2：同樣 1013 且 I+4821 開，寫 L+936=1、`11B6054=1013`。若新 P+836 為零且判不同，或 P+836 為零、判同但 `11B604C=0` 且原 `11B6054=1017`，才在這段寫 `11B604C=2`，再看 permit 到 `A37D60` 建 6625。',
                '* 這裡不模擬其他參數、鏡頭模式或[後續階段](restarts.md)；也不是 Host 那組 +188、進攻秒數。',
            ],
        ],
        check,
    )
