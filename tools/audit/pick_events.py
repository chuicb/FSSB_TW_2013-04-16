"""Dispatch by the current group at the instant of C.v25, not by the name passed to v11 earlier."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import direct, string
from passing_probe import CHAR, hx, indexed, slots
from pick_probe import document

TABLES = {
    'pick-notify-sites': 'target caller callVA',
    'pick-events': 'atom no flag1764 team C1744 found K renderArg set1904 clear2024 awardVA clock',
    'pick-catch': 'C1744 F access kind call89',
    'pick-ends': 'typeMatch event hold group set1888 tryHold clear1904 call4E2890 later52D7C0',
}


class Effects(NamedTuple):
    cue: int | None = None
    set1904: bool = False
    clear2024: bool = False
    award: int | None = None
    clock: int | None = None


def receive(atom, no, team, block, found, k):
    """C.v25 with group 23 throughout. clear2024 assumes the other C initially has a set byte."""
    if atom == 'BallIn':
        return Effects((2 if team else 1) if no == 4 else None)
    require(atom == 'CatchIn', 'In notice')
    hit = bool(block == 3 and found)
    return Effects(
        None,
        True,
        bool(found and block != 7),
        0x530282 if hit else None,
        (24 if k == 2 else 20) if hit else None,
    )


def notify(block, f, access, kind):
    return bool(block in (2, 7) and access and (not f or (f & 0x24 or f == 128) and kind == 1))


def end(kind, atom, hold, group):
    """Common AnimEnd flow only (after the two special initial cases)."""
    accepted = bool(kind and atom == 'AnimEnd' and not hold)
    return tuple(map(int, (accepted and group != 29, accepted, accepted, accepted and group == 23, accepted)))


def verify(c, record):
    slots(c, CHAR, {25: 0x52EF50, 11: 0xB40680})
    direct(
        c,
        'pick-notify-sites',
        {
            0x4F4300: (0x52FA38, 0x530206),
            0x4E2890: (0x52F5A4,),
            0x52D2E0: (0x50D21C, 0x50D673, 0x50D7EE, 0x50D9A1),
        },
        record,
    )
    for pc, key in (
        (0x52F391, 'AnimEnd'),
        (0x52F3DD, 'B_STAND_HOLD_1'),
        (0x52F491, 'B_STAND_HOLD_1'),
        (0x52FF9C, 'BallIn'),
        (0x5301C5, 'CatchIn'),
    ):
        require(string(c, pc) == key, key)
    require(indexed(c, 0x5346F4, 22, 0x534774) == 0x52F59E, 'C.v25 group 23')
    instructions(
        c,
        {
            0x52EF9B: 'cmp eax, dword ptr [0x11ed7b0]',
            0x52EFA1: 'sete cl',
            0x52EFA9: 'je 0x5346bf',
            0x52F391: 'push 0x107f5d4',
            0x52F3D1: 'cmp eax, dword ptr [edx]',
            0x52F3D3: 'sete cl',
            0x52F3DB: 'je 0x52f425',
            0x52F3DD: 'push 0x1078e3c',
            0x52F40D: 'cmp edx, dword ptr [ecx]',
            0x52F40F: 'setne al',
            0x52F417: 'je 0x52f425',
            0x52F46F: 'je 0x52f779',
            0x52F47B: 'cmp dword ptr [eax + 0x5dc], 0x1d',
            0x52F482: 'je 0x52f491',
            0x52F48A: 'mov byte ptr [ecx + 0x760], 1',
            0x52F491: 'push 0x1078e3c',
            0x52F4B8: 'fldz',
            0x52F4BE: 'fldz',
            0x52F4C3: 'push 0',
            0x52F4C6: 'fldz',
            0x52F4CC: 'fld1',
            0x52F4E0: 'mov eax, dword ptr [edx + 0x600]',
            0x52F4E7: 'push 0',
            0x52F4F7: 'mov eax, dword ptr [edx + 0x2c]',
            0x52F4FA: 'call eax',
            0x52F506: 'mov byte ptr [ecx + 0x770], 0',
            0x52F513: 'mov eax, dword ptr [edx + 0x5dc]',
            0x52F525: 'sub ecx, 1',
            0x52F52E: 'cmp dword ptr [ebp - 0x6578], 0x36',
            0x52F535: 'ja 0x52f769',
            0x52F541: 'movzx eax, byte ptr [edx + 0x534774]',
            0x52F548: 'jmp dword ptr [eax*4 + 0x5346f4]',
            0x52F5A4: 'call 0x4e2890',
            0x52F5A9: 'jmp 0x52f769',
            0x52F76F: 'call 0x52d7c0',
            0x52FA38: 'call 0x4f4300',
            0x52FF9C: 'push 0x107f594',
            0x52FFBD: 'cmp eax, dword ptr [edx]',
            0x52FFD1: 'je 0x530082',
            0x52FFDD: 'cmp dword ptr [eax + 0x5dc], 0x17',
            0x52FFE4: 'jne 0x530030',
            0x52FFF3: 'cmp edx, 4',
            0x52FFF6: 'jne 0x53002e',
            0x530004: 'cmp dword ptr [ecx + 0x20], 0',
            0x530008: 'jne 0x53001d',
            0x53000C: 'push 1',
            0x53000E: 'push 3',
            0x530016: 'call 0x49b2a0',
            0x53001F: 'push 2',
            0x530021: 'push 3',
            0x530029: 'call 0x49b2a0',
            0x53002E: 'jmp 0x53007d',
            0x530036: 'cmp dword ptr [edx + 0x5dc], 0x12',
            0x530045: 'cmp dword ptr [eax + 0x6d4], 0',
            0x53004C: 'je 0x53007d',
            0x53005A: 'movzx eax, byte ptr [edx + 0x544]',
            0x530063: 'jne 0x53007d',
            0x530078: 'call 0x4d6650',
            0x53007D: 'jmp 0x5346b7',
        },
    )
    instructions(
        c,
        {
            0x5301C5: 'push 0x107f584',
            0x5301E6: 'cmp edx, dword ptr [ecx]',
            0x5301FA: 'je 0x530378',
            0x530206: 'call 0x4f4300',
            0x530211: 'cmp dword ptr [edx + 0x6d0], 3',
            0x530218: 'jne 0x530373',
            0x530248: 'mov edx, dword ptr [ecx + 0x590]',
            0x530252: 'call 0x57b2b0',
            0x53025A: 'cmp dword ptr [ebp - 0x64], 0',
            0x53025E: 'je 0x530373',
            0x530267: 'mov ecx, dword ptr [eax + 0x28]',
            0x53026A: 'call 0x53a3d0',
            0x530275: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x530282: 'call 0x4d6650',
            0x53028D: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x53029A: 'call 0x52d4a0',
            0x53029F: 'mov dword ptr [0x11b604c], 0',
            0x5302C4: 'mov dword ptr [ebp - 0x2070], 0xffffffff',
            0x53030B: 'push 3',
            0x53031B: 'call edx',
            0x530354: 'cmp dword ptr [ebp - 0x63f0], 2',
            0x53035B: 'jne 0x530369',
            0x53035D: 'mov dword ptr [0x1188620], 0x18',
            0x530369: 'mov dword ptr [0x1188620], 0x14',
            0x530373: 'jmp 0x5346b7',
            0x52D4DB: 'sub eax, 7',
            0x52D4E4: 'cmp dword ptr [ebp - 0x2028], 0xe',
            0x52D4EB: 'ja 0x52d6f8',
            0x52D736: 'lea eax, [ebp - 0x200c]',
            0x52D771: 'push 0xb',
            0x52D781: 'call eax',
            0x4F4347: 'mov byte ptr [ecx + 0x770], 1',
            0x4F4354: 'mov eax, dword ptr [edx + 0x590]',
            0x4F435E: 'call 0x57b2b0',
            0x4F436C: 'cmp dword ptr [ecx + 0x6d0], 7',
            0x4F4373: 'je 0x4f4399',
            0x4F4375: 'cmp dword ptr [ebp - 0xc], 0',
            0x4F4379: 'je 0x4f4399',
            0x4F4381: 'movzx ecx, byte ptr [eax + 0x7e8]',
            0x4F438A: 'je 0x4f4399',
            0x4F4392: 'mov byte ptr [eax + 0x7e8], 0',
            0x4F439F: 'cmp dword ptr [ecx + 0x6d0], 2',
            0x4F43AE: 'cmp dword ptr [edx + 0x6d0], 7',
            0x4F43B5: 'jne 0x4f447d',
            0x4F43C5: 'call 0x5813c0',
            0x4F43CF: 'je 0x4f447d',
            0x4F440B: 'cmp dword ptr [ecx + 0xc], 0',
            0x4F440F: 'jne 0x4f4435',
            0x4F442B: 'mov eax, dword ptr [edx + 0x164]',
            0x4F4431: 'call eax',
            0x4F443B: 'and edx, 0x24',
            0x4F443E: 'jne 0x4f444c',
            0x4F4443: 'cmp dword ptr [eax + 0xc], 0x80',
            0x4F444A: 'jne 0x4f447d',
            0x4F4452: 'cmp dword ptr [ecx + 0x568], 1',
            0x4F4459: 'jne 0x4f447d',
            0x4F4475: 'mov eax, dword ptr [edx + 0x164]',
            0x4F447B: 'call eax',
            0x4F45C4: 'cmp dword ptr [edx + 0x5dc], 0x13',
            0x4F45CB: 'jne 0x4f4aeb',
            0x4F4692: 'call 0x480650',
            0x4F4AF1: 'cmp dword ptr [ecx + 0x5dc], 0x13',
            0x4F4AF8: 'jne 0x4f4d17',
            0x4F4C31: 'call 0x4d6650',
            0x50D5E5: 'cmp dword ptr [ebp + 0x14], 3',
            0x50D5E9: 'jne 0x50d69e',
            0x50D61D: 'mov dword ptr [ecx + 0x590], edx',
            0x50D629: 'mov dword ptr [eax + 0x6d0], 3',
            0x50D654: 'call 0x57b2b0',
            0x50D65F: 'cmp dword ptr [ebp - 0x454], 0',
            0x50D666: 'je 0x50d678',
            0x50D668: 'push 3',
            0x50D673: 'call 0x52d2e0',
            0x52D2ED: 'mov dword ptr [eax + 0x6d0], ecx',
            0x53A40F: 'mov byte ptr [edx + 0x6ca], 0',
        },
    )
    witnesses(
        c,
        {
            239591: '11ED7B0',
            239700: 'B_STAND_HOLD_1',
            239701: '!=',
            239709: '1888',
            239743: '1904',
            239782: '4E2890',
            239845: '52D7C0',
            239916: 'BlockIn',
            239919: '4F4300',
            240033: 'BallIn',
            240036: '== 23',
            240038: '== 4',
            240041: '3, 2, 0',
            240043: '3, 1, 0',
            240046: '== 18',
            240050: '4D6650',
            240073: 'CatchIn',
            240076: '4F4300',
            240077: '1744',
            240080: '1424',
            240083: '53A3D0',
            240084: '4D6650',
            240085: '52D4A0',
            240086: '11B604C',
            240099: '1188620',
            214545: '1904',
            214548: '1744',
            214554: '2024',
            214557: '== 7',
            214568: '356',
            214615: '== 19',
            214724: '== 19',
            214752: '4D6650',
            224507: '1424',
            224508: '1744',
            224512: '52D2E0',
            238479: '436',
            238640: '11, v7',
        },
    )


def report(c, record, check):
    verify(c, record)
    rows = table(
        '通知', '現號', '+1764', '+1744', '找到對象', '排 L+76 的 3', '設 +1904', '呼 4D6650', '重設秒'
    )
    for atom, n, flag, team, block, found, k in product(
        ('BallIn', 'CatchIn'), (2, 4, 5, 9), range(2), range(2), (0, 2, 3, 7), range(2), (0, 2)
    ):
        o = receive(atom, n, team, block, found, k)
        record(
            'pick-events',
            atom,
            n,
            flag,
            team,
            block,
            found,
            k,
            o.cue,
            int(o.set1904),
            int(o.clear2024),
            hx(o.award),
            o.clock,
        )
        if (
            not team
            and k == 2
            and (
                (atom == 'BallIn' and n in (4, 5) and not block and not found)
                or (atom == 'CatchIn' and n == 4 and (block, found) in ((0, 0), (3, 0), (3, 1)))
            )
        ):
            rows.append(
                row(
                    atom,
                    n,
                    flag,
                    block,
                    found,
                    o.cue or '—',
                    int(o.set1904),
                    hx(o.award) or '—',
                    o.clock or '—',
                )
            )
    for block, f, a, kind in product((0, 2, 3, 7, 8), (0, 2, 4, 32, 128), range(2), range(2)):
        record('pick-catch', block, f, a, kind, int(notify(block, f, a, kind)))
    for cond in product(range(2), ('AnimEnd', 'BallIn', 'CatchIn'), range(2), (4, 23, 29)):
        record('pick-ends', *cond, *end(*cond))
    document(
        'events',
        '同為第 6 幀附近，邏輯角色收到哪一種 In？',
        [
            [
                '## 先看當前組號，不是用檔名代判',
                '',
                '限 C.v25 `52EF50`，事件類別符合 `11ED7B0`、**當時** C+1500 還是 23。表列隊 0、K=2，兩個旗分開改，欄位只列該段呼叫／寫入，0 不表示把原值清零。不是所有組合都有該事件或實際可達。',
                *rows,
                '',
                '* `BallIn`：`52FFDD` 組 23 再看 +1509 是否 4，只有 4 按隊別排 [3、1 或 3、2](pick-render.md)。並未檢查 C+1764，**零旗也能排**。`530078 → 4D6650` 在另一支：組 **18**、+1748 非零、B+1348 零。',
                '* `CatchIn`：`530206 → 4F4300` 設 C+1904=1、以 C+1424 查對象；若 +1744≠7 且找到、對方 C+2024 非零可清。+1744=2 或 7 還有 `5813C0` 和 F、C+1384 的 **L.v89** 條件，見 `pick-catch`。這個函式較深的排 2、`4F4C31 → 4D6650` 在 **組 19**，不是這支組 23。',
            ],
            [
                '## 返回後確實還有一次判斷',
                '',
                '回到 `530211`，**+1744=3** 且查 +1424 找到人，才先 `53A3D0` 清對方部分計時，然後 `530282 → 4D6650` 對**自己**再做[那組角色、球列和鍵處理](pick-award.md)。接著 `52D4A0(當前組)`、清 `11B604C`，給介面命令 3 一個 −1，K=2 重設 `1188620` 為 24，其餘 20。`52D4A0` 中組 23 已超出其 7…21 選碼範圍，不套[組 7 的特效](passing-hud.md)。',
                '',
                '`50D5E5` 的 3 支可以寫自己 +1424 和 +1744=3，有對象還見 `52D2E0(3)`。這裡未證明這兩個欄位的組合能保留到組 23。**額外條件例，不是 F 表一定再授球**。[六人例](pick-example.md)另設 +1744=0；不能拿 +1764、J+20 或位置查詢的 +1748 代替它。',
            ],
            [
                '## 片尾另有前後兩件事',
                '',
                '`AnimEnd` 且另一名鍵不是 `B_STAND_HOLD_1`：對當前組 23，設 C+1888=1，先把 `B_STAND_HOLD_1`、倍率 1、過渡 0 交 C.v11，再清 C+1904。`52F513` 讀當前組，查 `534774 → 5346F4` 到 `52F59E`，呼[4E2890](pick-finish.md)。**回來還有** `52F76F → 52D7C0` 查[另一列 C+1260](pick-pop.md)。',
                '',
                '組 29 一開始就略過設 +1888；不是任一片尾都等於可以提案。`pick-ends` 只列這張共同表，未將其他先行特例納入。D 的 [BallIn／CatchIn／AnimEnd](pick-history.md) 不經這張表。',
            ],
        ],
        check,
    )
