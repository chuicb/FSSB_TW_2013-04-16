"""Follow the three arms of 4E1AF0, including immediate changes and the history calls on a miss."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import compact, sites, slot
from passing_probe import CHAR, hx, slots
from pick_probe import BALL, document
from pick_request import aim
from step_spatial import fmt, vec

TABLES = {
    'pick-apply': 'no third C1764in effective C1509 saveVia52CF00 putXYZ readBallVA turnVA awardVA B1272now historyVA clear1524',
    'pick-turn': 'no third C1764in oldPair prevPair nextPair playerIn Q12 ball C1064',
    'pick-aux': 'C1444 K P836 access flag6A24 B1347 B1338 B1345 B1341 unequal path render6_8 ui11_2 ui11_0 L91 L87 L90',
}


class Action(NamedTuple):
    flag: int
    no: int
    put: int
    ball: int
    turn: int
    history: int
    award: bool
    immediate: bool


def action(no, third, prior):
    """Group 23 only; assume C+1764 has not been changed by another operation at the recheck."""
    flag = prior if third == -1 else third
    if not flag:
        return Action(0, 10 if no == 9 else no, 0x4E2664, 0x4E26A2, 0x4E26CD, 0x4E26F7, False, False)
    if no == 9:
        return Action(flag, 9, 0x4E1C1D, 0x4E1C5B, 0x4E1C86, 0x4E1C9C, False, False)
    return Action(flag, no, 0x4E1D04, 0x4E1D43, 0x4E1D6E, 0x4E2496, True, no != 4)


def aux(role, k, blocked, local, enabled, b1347, b1338, b1345, b1341, unequal, active):
    """Main nonzero arm. local is 5813C0 && kind==1; active means B+1304 && !5DED00(...)."""
    turnover = role == 3 and (not k or not blocked)
    steal = role == 3 and enabled and not (b1345 or b1341 or b1338)
    other = enabled and active and ((b1345 and not b1341 and unequal) or (b1338 and not b1347))
    # L.v90 uses 5813C0 alone. Here C+1384 is fixed at 1.
    return tuple(map(int, (turnover, steal, other, local and steal, local and other, local)))


def verify(c):
    slots(c, CHAR, {40: 0x47CCC0})
    slots(c, BALL, {35: 0x47C800})
    require(sites(c, 0x4E1AF0, 0x49BCC0) == (0x4E1C9C, 0x4E2496, 0x4E26F7), 'three history writes')
    for v, target in ((87, 0xA2C180), (90, 0xA2C5F0), (91, 0xA2C6F0)):
        slot(c, 'Game', v, target)
    instructions(
        c,
        {
            0x4E1B14: 'cmp dword ptr [ebp + 0x10], -1',
            0x4E1B18: 'jne 0x4e1b30',
            0x4E1B1A: 'mov dword ptr [ebp - 4], 1',
            0x4E1B27: 'mov ecx, dword ptr [eax + 0x6e4]',
            0x4E1B2D: 'mov dword ptr [ebp + 0x10], ecx',
            0x4E1B8F: 'mov dword ptr [edx + 0x6e4], eax',
            0x4E1B95: 'cmp dword ptr [ebp + 0x10], 0',
            0x4E1B99: 'jne 0x4e1ba8',
            0x4E1B9F: 'cmp ecx, 9',
            0x4E1BA2: 'jne 0x4e1ba8',
            0x4E1BA4: 'mov byte ptr [ebp + 0xc], 0xa',
            0x4E1BA8: 'cmp dword ptr [ebp + 8], 0x17',
            0x4E1BAC: 'jne 0x4e1ca6',
            0x4E1BB6: 'cmp edx, 9',
            0x4E1BB9: 'jne 0x4e1ca6',
            0x4E1BBF: 'cmp dword ptr [ebp + 0x10], 0',
            0x4E1BC3: 'je 0x4e1ca6',
            0x4E1BD5: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x4E1BDB: 'mov dword ptr [eax + 0x5d8], edx',
            0x4E1BED: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x4E1BF3: 'mov byte ptr [eax + 0x5e4], dl',
            0x4E1C02: 'mov dword ptr [eax + 0x5dc], ecx',
            0x4E1C11: 'mov byte ptr [edx + 0x5e5], al',
            0x4E1C1D: 'add ecx, 0x4bc',
            0x4E1C23: 'mov edx, dword ptr [ebp + 0x14]',
            0x4E1C26: 'mov dword ptr [ecx], edx',
            0x4E1C28: 'mov eax, dword ptr [ebp + 0x18]',
            0x4E1C2B: 'mov dword ptr [ecx + 4], eax',
            0x4E1C2E: 'mov edx, dword ptr [ebp + 0x1c]',
            0x4E1C31: 'mov dword ptr [ecx + 8], edx',
            0x4E1C55: 'mov eax, dword ptr [edx + 0x8c]',
            0x4E1C5B: 'call eax',
            0x4E1C80: 'mov eax, dword ptr [edx + 0xa0]',
            0x4E1C86: 'call eax',
            0x4E1C8E: 'fstp dword ptr [ecx + 0x428]',
            0x4E1C94: 'push 0',
            0x4E1C9C: 'call 0x49bcc0',
            0x4E1CA1: 'jmp 0x4e26fc',
            0x4E1CA6: 'cmp dword ptr [ebp + 0x10], 0',
            0x4E1CAA: 'je 0x4e265e',
        },
    )
    instructions(
        c,
        {
            0x4E1CBC: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x4E1CC2: 'mov dword ptr [edx + 0x5d8], ecx',
            0x4E1CD4: 'mov cl, byte ptr [eax + 0x5e5]',
            0x4E1CDA: 'mov byte ptr [edx + 0x5e4], cl',
            0x4E1CE9: 'mov dword ptr [edx + 0x5dc], eax',
            0x4E1CF8: 'mov byte ptr [ecx + 0x5e5], dl',
            0x4E1D04: 'add eax, 0x4bc',
            0x4E1D09: 'mov ecx, dword ptr [ebp + 0x14]',
            0x4E1D0C: 'mov dword ptr [eax], ecx',
            0x4E1D0E: 'mov edx, dword ptr [ebp + 0x18]',
            0x4E1D11: 'mov dword ptr [eax + 4], edx',
            0x4E1D14: 'mov ecx, dword ptr [ebp + 0x1c]',
            0x4E1D17: 'mov dword ptr [eax + 8], ecx',
            0x4E1D3D: 'mov eax, dword ptr [edx + 0x8c]',
            0x4E1D43: 'call eax',
            0x4E1D68: 'mov eax, dword ptr [edx + 0xa0]',
            0x4E1D6E: 'call eax',
            0x4E1D76: 'fstp dword ptr [ecx + 0x428]',
            0x4E1D88: 'movzx ecx, byte ptr [eax + 0x546]',
            0x4E1DC6: 'mov eax, dword ptr [edx + 0x508]',
            0x4E1DD0: 'call 0x581290',
            0x4E1DE8: 'mov ecx, dword ptr [eax + 0x508]',
            0x4E1DF2: 'call 0x57b2b0',
            0x4E1E06: 'cmp edx, dword ptr [ecx + 0x20]',
            0x4E1E0B: 'push 9',
            0x4E1E14: 'call 0x438e30',
            0x4E1E25: 'mov byte ptr [ecx + 0x53b], 0',
            0x4E1E38: 'mov byte ptr [eax + 0x53c], 1',
            0x4E1E4B: 'mov byte ptr [edx + 0x542], 0',
            0x4E1E5E: 'mov byte ptr [ecx + 0x546], 0',
            0x4E1E6B: 'cmp dword ptr [edx + 0x5a4], 3',
            0x4E1E72: 'jne 0x4e203e',
            0x4E1EA3: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4E1EB6: 'je 0x4e1ee2',
            0x4E1EC4: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4E1ECD: 'jne 0x4e1ee0',
            0x4E1ED1: 'push 8',
            0x4E1ED3: 'push 6',
            0x4E1EDB: 'call 0x49b2a0',
            0x4E1EE4: 'push 8',
            0x4E1EE6: 'push 6',
            0x4E1EEE: 'call 0x49b2a0',
            0x4E1EF3: 'cmp dword ptr [0x11b6a24], 0',
            0x4E1F0C: 'movzx edx, byte ptr [ecx + 0x541]',
            0x4E1F27: 'movzx edx, byte ptr [ecx + 0x53d]',
            0x4E1F42: 'movzx edx, byte ptr [ecx + 0x53a]',
            0x4E1F5B: 'call 0x5813c0',
            0x4E1F6D: 'cmp dword ptr [edx + 0x568], 1',
            0x4E1F92: 'mov eax, dword ptr [edx + 0x16c]',
            0x4E1FA9: 'mov dword ptr [ebp - 0x201c], 2',
            0x4E202C: 'push 0xb',
            0x4E2036: 'mov edx, dword ptr [eax + 0xa0]',
            0x4E214C: 'call 0x438e30',
            0x4E215F: 'cmp dword ptr [0x11b6a24], 0',
            0x4E2178: 'movzx edx, byte ptr [ecx + 0x541]',
            0x4E2181: 'je 0x4e21c0',
            0x4E218F: 'movzx edx, byte ptr [ecx + 0x53d]',
            0x4E2198: 'jne 0x4e21c0',
            0x4E21B2: 'mov ecx, dword ptr [ecx + 0x550]',
            0x4E21B8: 'cmp ecx, dword ptr [eax + 0x560]',
            0x4E21BE: 'jne 0x4e21f6',
            0x4E21CC: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4E21D5: 'je 0x4e2325',
            0x4E21E7: 'movzx ecx, byte ptr [eax + 0x543]',
            0x4E21F0: 'jne 0x4e2325',
            0x4E2202: 'cmp dword ptr [eax + 0x518], 0',
            0x4E2221: 'call 0x5ded00',
            0x4E222B: 'jne 0x4e2325',
            0x4E223B: 'call 0x5813c0',
            0x4E224D: 'cmp dword ptr [eax + 0x568], 1',
            0x4E2270: 'mov eax, dword ptr [edx + 0x15c]',
            0x4E228A: 'mov dword ptr [ebp - 0x402c], 0',
            0x4E230D: 'push 0xb',
            0x4E231D: 'mov edx, dword ptr [eax + 0xa0]',
            0x4E2323: 'call edx',
        },
    )
    instructions(
        c,
        {
            0x4E2325: 'cmp dword ptr [0x11b6a6c], 0',
            0x4E232C: 'je 0x4e23c2',
            0x4E233E: 'movzx edx, byte ptr [ecx + 0x543]',
            0x4E2347: 'je 0x4e23c2',
            0x4E2353: 'call 0x5813c0',
            0x4E235D: 'je 0x4e23af',
            0x4E2365: 'cmp dword ptr [edx + 0x568], 1',
            0x4E236C: 'jne 0x4e23af',
            0x4E237A: 'call 0xa2c280',
            0x4E23AA: 'call 0xa15380',
            0x4E23BB: 'mov byte ptr [eax + 0x543], 0',
            0x4E23CE: 'mov byte ptr [edx + 0x53a], 0',
            0x4E23E1: 'mov byte ptr [ecx + 0x541], 0',
            0x4E23F4: 'mov byte ptr [eax + 0x53d], 0',
            0x4E2405: 'call 0x5813c0',
            0x4E240F: 'jne 0x4e2448',
            0x4E241D: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4E2424: 'jne 0x4e2448',
            0x4E2435: 'push 2',
            0x4E2443: 'call 0xa31600',
            0x4E244E: 'cmp dword ptr [eax + 0x6e4], 0',
            0x4E2455: 'je 0x4e246f',
            0x4E245D: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4E2463: 'push edx',
            0x4E246A: 'call 0x4d6650',
            0x4E2473: 'cmp eax, 4',
            0x4E2476: 'je 0x4e248e',
            0x4E2484: 'mov dword ptr [edx + 0x4f8], 1',
            0x4E248E: 'push 0',
            0x4E2496: 'call 0x49bcc0',
            0x4E249B: 'push 0',
            0x4E249D: 'push 0',
            0x4E24A5: 'call 0x52d1a0',
            0x4E24B4: 'call 0x5813c0',
            0x4E24BE: 'je 0x4e261a',
            0x4E24D0: 'cmp dword ptr [eax + 0x80], 5',
            0x4E2504: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4E2517: 'je 0x4e252a',
            0x4E2525: 'call 0xa2b250',
            0x4E2544: 'mov eax, dword ptr [edx + 0x168]',
            0x4E254A: 'call eax',
            0x4E254C: 'cmp dword ptr [0x11b6aec], 0',
            0x4E257B: 'cmp dword ptr [ebp - 4], 0',
            0x4E25AA: 'mov al, byte ptr [edx + 0x24b]',
            0x4E25B0: 'add al, 1',
            0x4E25B8: 'mov byte ptr [ecx + 0x24b], al',
            0x4E25E5: 'cmp ecx, 4',
            0x4E25EE: 'cmp edx, 5',
            0x4E25F7: 'cmp eax, 6',
            0x4E25FC: 'push 0x27',
            0x4E2605: 'call 0x438e30',
            0x4E260C: 'push 0x26',
            0x4E2615: 'call 0x438e30',
            0x4E261E: 'cmp ecx, 4',
            0x4E2621: 'jne 0x4e2659',
            0x4E262F: 'cmp dword ptr [eax + 0x20], 0',
            0x4E2637: 'push 1',
            0x4E2639: 'push 3',
            0x4E2641: 'call 0x49b2a0',
            0x4E264A: 'push 2',
            0x4E264C: 'push 3',
            0x4E2654: 'call 0x49b2a0',
            0x4E2659: 'jmp 0x4e26fc',
            0xA2C644: 'cmp dword ptr [edx + 0xc], 0',
            0xA2C64D: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA2C656: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA2C69F: 'push 0x1b7c',
            0xA2C6A4: 'call 0xc6e600',
            0xA2C6AF: 'cmp dword ptr [ebp - 0xc], 0',
            0xA2C6C6: 'push 0x1b7c',
            0xA2C6D0: 'call 0xc6e650',
        },
    )
    instructions(
        c,
        {
            0x4E2664: 'add ecx, 0x4bc',
            0x4E266A: 'mov edx, dword ptr [ebp + 0x14]',
            0x4E266D: 'mov dword ptr [ecx], edx',
            0x4E266F: 'mov eax, dword ptr [ebp + 0x18]',
            0x4E2672: 'mov dword ptr [ecx + 4], eax',
            0x4E2675: 'mov edx, dword ptr [ebp + 0x1c]',
            0x4E2678: 'mov dword ptr [ecx + 8], edx',
            0x4E269C: 'mov eax, dword ptr [edx + 0x8c]',
            0x4E26A2: 'call eax',
            0x4E26C7: 'mov eax, dword ptr [edx + 0xa0]',
            0x4E26CD: 'call eax',
            0x4E26D5: 'fstp dword ptr [ecx + 0x428]',
            0x4E26EA: 'call 0x52cf00',
            0x4E26EF: 'push 0',
            0x4E26F7: 'call 0x49bcc0',
            0x52CF4A: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x52CF50: 'mov dword ptr [eax + 0x5d8], edx',
            0x52CF5C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x52CF62: 'mov byte ptr [eax + 0x5e4], dl',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x52D1AD: 'mov dword ptr [eax + 0x5f4], ecx',
            0x52D1B9: 'mov byte ptr [edx + 0x5f8], al',
        },
    )
    witnesses(
        c,
        {
            206885: '-1',
            206888: '1764',
            206892: '1764',
            206894: '= 10',
            206895: '== 23',
            206901: '1212',
            206907: '1064',
            206912: '49BCC0',
            206918: '1500',
            206921: '1216',
            206926: '1064',
            206939: '1339',
            206940: '1340',
            206948: '6, 8, 0',
            206960: '364',
            206967: '11, v29',
            206990: '1347',
            206995: '348',
            207002: '11, v24',
            207011: '1347',
            207017: 'A31600',
            207018: '1764',
            207019: '4D6650',
            207020: '!= 4',
            207021: '1272',
            207023: '52D1A0',
            207032: '360',
            207037: '587',
            207045: '39)',
            207050: '38)',
            207057: '3, 2, 0',
            207059: '3, 1, 0',
            207064: '1212',
            207070: '1064',
            207075: '52CF00',
            207076: '49BCC0',
            238274: '1496',
            238275: '1508',
            238276: '1500',
            238277: '1509',
            827644: '128',
            827648: '7036',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('入號', '第三實參', '原旗', '新號', '旗', '位置', '排 J', '呼 4D6650', '直寫 1')
    for n, x, old in product(range(1, 11), (-1, 0, 1), (0, 1)):
        a = action(n, x, old)
        record(
            'pick-apply',
            n,
            x,
            old,
            a.flag,
            a.no,
            int(not a.flag),
            hx(a.put),
            hx(a.ball),
            hx(a.turn),
            '4E246A' if a.award else '',
            1 if a.immediate else '',
            hx(a.history),
            int(a.award),
        )
        if n == 9 and x == -1 or n in (1, 4, 5) and old == 0 and x in (0, 1):
            rows.append(row(n, x, old, a.no, a.flag, hx(a.put), hx(a.history), int(a.award), int(a.immediate)))
    for n, x, old in ((4, 0, 0), (4, 1, 0), (9, -1, 1), (9, -1, 0)):
        a = action(n, x, old)
        for oldpair in ('2:25', '23:25', '23:4'):
            for z in (5, 7):
                q = vec((0, 0, 6.75))
                b = vec((0, 0.44, z))
                record(
                    'pick-turn',
                    n,
                    x,
                    old,
                    oldpair,
                    oldpair,
                    f'23:{a.no}',
                    fmt((0.5, 0, 6)),
                    fmt(q),
                    fmt(b),
                    compact(aim(q, b)),
                )
    for cond in product((2, 3), (0, 2), *[(0, 1)] * 9):
        record('pick-aux', *cond, *aux(*cond))
    document(
        'apply',
        '零也轉身，9 可能變成 10，4 多等一站',
        [
            [
                '## 角色套用 4E1AF0',
                '',
                '這裡的「旗」只指 **C+1764**。取[第三實參](pick-pop.md)，若為 −1 先換成舊旗。`4E1B8F` 存回。若值零且號 9，`4E1BA4` 把本次號改 **10**。下列假定中途沒有其他人改旗。',
                *rows,
                '',
                '* 三路都有 C+1500、+1509 → +1496、+1508 備份，然後寫新組號。若提案留下 `23:25`，這裡備份的就是它，不復原成 `2:25`。零臂透過 `52CF00`，在位置和轉身**之後**才改組號。',
                '* 三路也都抄 Q+12 的 XYZ 至 C+1212，取當下 B.v35，再呼 C.v40 存 C+1064。不同於[提案時的局部值](pick-request.md)。`pick-turn` 另給人在 (0,0,6.75)，球同 X、Z=5/7，結果是 0／π 附近。',
                '* 非零的 `23:9` 走 `4E1C9C` 即出，**不再授球**。零臂也排[動作列 J](pick-history.md)；兩者都沒有 `4E24A5` 的清 +1524/+1528。',
                '* 非零、非 9：先做下面的事；`4E244E` **重讀** +1764，非零才 `4E246A`。回來之後只比號是不是 4，不是就直寫 B+1272=1。2、5、6 等都直寫，別用動作看起來像不像撲球區分。見[球與角色的更新](pick-award.md)。',
            ],
            [
                '## 非零非 9：先看舊角色和球旗',
                '',
                '1. B+1350 非零可另查 +1288 和隊別。`4E1E25…5E` 寫 B+1339/1340/1346/1350 為 0/1/0/0。舊 C+1444=3 且（K=0 或 P+836=0）時 `49B2A0(6,8,0)`。',
                '2. `11B6A24` 開，舊角色 3 且 B+1345、1341、1338 皆零，見 [UI 命令 11](passing-hud.md) 的隊、2。另臂為隊、0：同開關，B+1304 有物件且 `5DED00` 為零，另需「+1345 非零、1341 零、1360≠1376」或「1338 非零、1347 零」。兩處各在 `5813C0` 成立且 C+1384=1 時另呼 L.v91／v87，**不是**以此門擋介面。`pick-aux` 固定 C+1384=1，`access` 欄是 `5813C0`，`flag6A24` 欄是 `11B6A24`。',
                '3. `11B6A6C` 開且 B+1347 非零，`4E23BB` 清它，**不要求**這人是本機。否則 +1347 可以繼續影響其他角色。隨後清 B+1338/1345/1341；若 `5813C0` 不過且球已是 1，另 `A31600(2,鍵)`。',
                '4. 授球、排 J、清自己 +1524/+1528 後重查 `5813C0`。若過，階段 5 且 K≠0 另呼 `A2B250`，並不論階段呼 L.v90。Game 的 `A2C5F0` 限 F=0/16/128 才見 7036；還有不同條件的 +587、`438E30` 的 39（4…6）或 38。不是每次都加一或每層都用這張表。',
                '5. 函式末端號 4 又排 [L+76 的 3](pick-render.md)，這一站不看上述本機測試。此處列條件和呼叫，不推實際統計。',
            ],
        ],
        check,
    )
