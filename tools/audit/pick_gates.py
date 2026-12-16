"""Two different times in C.v62: input before the group switch, ordinary recovery inside it."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import direct, string
from passing_probe import CHAR, hx, indexed, slots
from pick_probe import document

TABLES = {
    'pick-entrances': 'target caller callVA',
    'pick-switch': 'group entryVA callVA handler slot checks pickup',
    'pick-gates': 'K loaded flag6C74 phase G324 P836 group checkD18A0 groupCall normal',
    'pick-filters': 'group ball F kind key L1420 area exitVA skipY',
    'pick-after-hit': 'group no role end direction C2160 afterGroup afterNo ifUnchanged',
}
RUN = 0x4DFC60
BOX = 0x526CE0
PATHS = {
    1: (0x48554E, 0x485569, 0x4DF450, 104, '入口跳過'),
    2: (0x485599, 0x4855B4, RUN, 107, '跑動'),
    4: (0x485895, 0x4858A2, 0x4DE7B0, None, 'ORIGIN'),
    23: (0x4855FB, 0x485608, 0x4E2710, None, '取球動作'),
    29: (0x48574A, 0x485757, 0x525EE0, None, '面對'),
    30: (0x485773, 0x485780, BOX, None, '卡位'),
}


def before(k, loaded, phase, ui, blocked, force=False):
    if loaded and (force or phase == 1) and not ui and not blocked:
        return 0x48543F if k == 2 else 0x4854D1
    return None


def normal(group, loaded=True):
    if loaded:
        return {2: RUN, 30: BOX}.get(group)
    return None


def filter_exit(group, ball, mode, kind, key, lookup):
    """Return target jumping past the area test or None. Not reaching *either* handler is separate."""
    require(group in (2, 30), 'ordinary handler')
    if ball != 2:
        return 0x4E0E24 if group == 2 else 0x52715A
    if group == 2:
        if kind != 0:
            skip = mode in (258, 1026, 4098, 16386)
        else:
            skip = (mode == 258 and lookup == key) or (mode in (8194, 16386) and key == 4)
        if skip:
            return 0x4E0E84
    return None


def recover(group, number, end, direction):
    """Only the two starting action pairs of the fixed sample. K=2, no intervening updates."""
    require((group, number) in ((4, 10), (29, 1)), '4:10 / 29:1 sample')
    if group == 4 and end:
        return (2, 25) if direction else (1, 19)
    return group, number


def verify(c, record):
    slots(
        c,
        CHAR,
        {25: 0x52EF50, 62: 0x484EC0, 83: 0x4D44F0, 99: 0x49B900, 104: 0x4DF450, 107: RUN, 108: 0x4DB330},
    )
    direct(
        c,
        'pick-entrances',
        {
            0x4D18A0: (0x48543F, 0x4854D1, 0x9624F2, 0x962584, 0x96912E, 0x9691C0),
            0x4C86C0: (0x4D1906, 0x4D19D4),
            0x4C8DF0: (),
            BOX: (0x485780, 0x962833, 0x96946F),
        },
        record,
    )
    instructions(
        c,
        {
            0x485258: 'cmp dword ptr [ecx + 0x604], 0',
            0x48525F: 'jne 0x485266',
            0x485261: 'jmp 0x486323',
            0x485273: 'call 0xb40ec0',
            0x485280: 'call 0xb41540',
            0x4852D5: 'call 0x547fa0',
            0x4852E7: 'call 0x5487f0',
            0x485320: 'cmp dword ptr [0x11b6c74], 0',
            0x485327: 'jne 0x485342',
            0x485335: 'cmp dword ptr [eax + 0x80], 1',
            0x48533C: 'jne 0x48550c',
            0x485354: 'mov cl, byte ptr [eax + 0x144]',
            0x485369: 'jne 0x48550c',
            0x48537B: 'movzx edx, byte ptr [ecx + 0x344]',
            0x485384: 'jne 0x48550c',
            0x4853E4: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4853F0: 'cmp dword ptr [ebp - 0xc8], 2',
            0x4853F7: 'jne 0x4854a0',
            0x48541B: 'call 0x4ccee0',
            0x48542D: 'call 0x4cd420',
            0x48543F: 'call 0x4d18a0',
            0x48549E: 'jmp 0x48550c',
            0x4854AD: 'call 0x4ccee0',
            0x4854BF: 'call 0x4cd420',
            0x4854D1: 'call 0x4d18a0',
            0x485512: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x485524: 'sub edx, 1',
            0x48552D: 'cmp dword ptr [ebp - 0xdc], 0x36',
            0x485534: 'ja 0x48598c',
            0x485540: 'movzx ecx, byte ptr [eax + 0x4863c4]',
            0x485547: 'jmp dword ptr [ecx*4 + 0x486334]',
        },
    )
    instructions(
        c,
        {
            0x485563: 'mov edx, dword ptr [eax + 0x1a0]',
            0x485569: 'call edx',
            0x4855AE: 'mov eax, dword ptr [edx + 0x1ac]',
            0x4855B4: 'call eax',
            0x4855C2: 'movzx eax, byte ptr [edx + 0x344]',
            0x4855CB: 'jne 0x4855df',
            0x4855DA: 'call 0x48f5c0',
            0x485608: 'call 0x4e2710',
            0x485757: 'call 0x525ee0',
            0x485780: 'call 0x526ce0',
            0x4858A2: 'call 0x4de7b0',
            0x4DF47F: 'xor eax, eax',
            0x4DF481: 'je 0x4df610',
            0x4DE7D8: 'push 0x107e5bc',
            0x4DE802: 'call 0xb3ae20',
            0x525EF5: 'cmp dword ptr [eax + 0x5a4], 3',
            0x525FE9: 'cmp dword ptr [edx + 0x4f8], 3',
            0x526036: 'call 0x526ac0',
            0x526D74: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x526D7B: 'cmp eax, 0x14',
            0x526D7E: 'je 0x526fb8',
            0x526E12: 'call 0x478250',
            0x526FC4: 'cmp dword ptr [edx + 0x4f8], 2',
            0x526FCB: 'jne 0x52715a',
        },
    )
    instructions(
        c,
        {
            0x4E0B74: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4E0B7B: 'jne 0x4e0e24',
            0x4E0BBB: 'cmp dword ptr [edx + 0x568], 0',
            0x4E0BC2: 'jne 0x4e0c3d',
            0x4E0BD0: 'cmp dword ptr [ebp - 0x3ec], 0x102',
            0x4E0BDA: 'je 0x4e0bf6',
            0x4E0BDC: 'cmp dword ptr [ebp - 0x3ec], 0x2002',
            0x4E0BE6: 'je 0x4e0c25',
            0x4E0BE8: 'cmp dword ptr [ebp - 0x3ec], 0x4002',
            0x4E0BF2: 'je 0x4e0c25',
            0x4E0C16: 'cmp ecx, dword ptr [eax + 0x58c]',
            0x4E0C1C: 'jne 0x4e0c23',
            0x4E0C1E: 'jmp 0x4e0e84',
            0x4E0C31: 'cmp dword ptr [eax], 4',
            0x4E0C34: 'jne 0x4e0c3b',
            0x4E0C36: 'jmp 0x4e0e84',
            0x4E0C3B: 'jmp 0x4e0c99',
            0x4E0C43: 'and edx, 2',
            0x4E0C46: 'je 0x4e0c99',
            0x4E0C54: 'cmp dword ptr [ebp - 0x3f0], 0x1002',
            0x4E0C5E: 'jg 0x4e0c86',
            0x4E0C60: 'cmp dword ptr [ebp - 0x3f0], 0x1002',
            0x4E0C6A: 'je 0x4e0c94',
            0x4E0C6C: 'cmp dword ptr [ebp - 0x3f0], 0x102',
            0x4E0C76: 'je 0x4e0c94',
            0x4E0C78: 'cmp dword ptr [ebp - 0x3f0], 0x402',
            0x4E0C82: 'je 0x4e0c94',
            0x4E0C86: 'cmp dword ptr [ebp - 0x3f0], 0x4002',
            0x4E0C90: 'je 0x4e0c94',
            0x4E0C94: 'jmp 0x4e0e84',
            0x4E0E2A: 'fld dword ptr [edx + 0x4c0]',
            0x4E0E7E: 'fstp dword ptr [edx + 0x4c0]',
            0x4E0E88: 'ret 4',
        },
    )
    instructions(
        c,
        {
            0x52F6F1: 'call 0x4de840',
            0x52F579: 'call 0x526860',
            0x4DE84C: 'mov dword ptr [eax + 0x870], 1',
            0x4DE869: 'mov edx, dword ptr [eax + 0x14c]',
            0x4DE86F: 'call edx',
            0x4DE876: 'je 0x4dec03',
            0x4DEA24: 'cmp edx, 0xa',
            0x4DEA27: 'je 0x4dea38',
            0x4DEA38: 'push 0x19',
            0x4DEA6C: 'mov eax, dword ptr [edx + 0x1b0]',
            0x4DEA72: 'call eax',
            0x4DED3D: 'cmp edx, 0xa',
            0x4DED40: 'je 0x4ded51',
            0x4DED51: 'push 0x13',
            0x4DED53: 'push 1',
            0x4DED58: 'call 0x52cf00',
            0x4DEED5: 'mov edx, dword ptr [eax + 0x18c]',
            0x4DEEDB: 'call edx',
            0x4DB5AA: 'cmp dword ptr [ecx + 0x870], 0',
            0x4DB9DC: 'call 0x52cf00',
        },
    )
    require(string(c, 0x4DE7D8) == 'ORIGIN', '4DE7B0 position')
    for group, (start, *_) in PATHS.items():
        require(indexed(c, 0x486334, group - 1, 0x4863C4) == start, 'v62 action')
    witnesses(
        c,
        {
            165737: '1540',
            165747: '11B6C74',
            165750: '836',
            165760: '4D18A0',
            165771: '4D18A0',
            165778: '1500',
            165785: '428',
            165829: '4E2710',
            165848: '525EE0',
            165852: '526CE0',
            204075: '10',
            204086: '2160',
            205458: 'B3AE20',
            205489: '540)',
            205524: '0xA:',
            205545: '25)',
            205592: '0xA:',
            205608: '19)',
            205622: '396)',
            206425: '1272',
            206428: '1384',
            206450: '1420',
            206453: '8194',
            206483: '1216',
            235028: '1272',
            235436: '1509',
            235492: '1272',
            239750: '4DE840',
            239800: '1509',
        },
    )


def report(c, record, check):
    verify(c, record)
    rows = table('分派時的組', '表落點', '呼叫點', '函式', '槽', '本段', '普通取球')
    for g, (start, pc, fn, slot, name) in PATHS.items():
        fields = g, hx(start), hx(pc), hx(fn), slot or '', name, int(bool(normal(g)))
        rows.append(row(*fields))
        record('pick-switch', *fields)
    for k, loaded, force, phase, ui, blocked, g in product(
        (1, 2), range(2), range(2), (1, 5), range(2), range(2), PATHS
    ):
        record(
            'pick-gates',
            k,
            loaded,
            force,
            phase,
            ui,
            blocked,
            g,
            hx(before(k, loaded, phase, ui, blocked, force)),
            hx(PATHS[g][1] if loaded else None),
            hx(normal(g, loaded)),
        )
    for g, state, f, kind, key, who in product(
        (2, 30), (1, 2, 3), (0, 2, 258, 1026, 4098, 8194, 16386, 262146), (0, 1, 2), (2, 4), (2, 4)
    ):
        out = filter_exit(g, state, f, kind, key, who)
        record('pick-filters', g, state, f, kind, key, who, int(not out), hx(out), int(out == 0x4E0E84))
    for (g, n, r), end, key in product(((4, 10, 2), (29, 1, 3)), range(2), range(2)):
        new, no = recover(g, n, end, key)
        record('pick-after-hit', g, n, r, end, key, 1 if g == 4 and end else '', new, no, hx(normal(new)))
    document(
        'gates',
        '誰有機會測？站著、跑動、面對、卡位的入口不相同',
        [
            [
                '## 先撲球，再按當時的組分派',
                '',
                '以下限 C 表 `1082624`，球狀態 2，已到相應指令。不假定一輪內狀態不變。`485258` 要 C+1540 非零。`B40EC0 → B41540` 推進舊段、處理通知，還有 v63 等，再看以下兩站。',
                '',
                '1. `11B6C74` 非零或 L+128=1，且 G+324=0、P+836=0，才到這批輸入檢查。`4CCEE0`、`4CD420` 在前，[4D18A0](pick-dive.md) 在後：K=2 是 `48543F`，其餘 `4854D1`。是兩條路各一次，不是查兩次。同一球狀態也有[跳球及撥球的其他門](opening-toss.md)。',
                '2. 未進也可到 `48550C`。`485512` **再讀** C+1500，減一後查 `4863C4 / 486334`。若之前[已寫成 23](pick-request.md)，就不是以原組 2 測普通撿球。`pick-gates` 的 group 是此刻輸入，不是這輪剛進來的值。',
                *rows,
                '',
                '`4DF450` 的五個取球呼叫都在 `xor eax,eax; je 4DF610` 略過的區間。組 2 先進 v107，才判斷 P+836 是否略過 `48F5C0`。組 30 的 20 號由 `526D7E` 跳過位移，**仍到 `526FC4`**。組 29 的 `525EE0 → 526AC0` 另查的是球 3，不能把 29:1 當成 30:20。只談此分派，不排除其他路先換組。',
            ],
            [
                '## 跑動支還有哪幾個早退',
                '',
                '球不是 2：組 2 跳 `4E0E24`，仍做 Y 尾段；組 30 跳 `52715A`。球是 2：v107 在[查距離](pick-normal.md)前讀 I+4740 記 F，以下命中時跳 `4E0E84`，連[尾段 Y 校正](step-speed.md)也略過。',
                '',
                '* C+1384 非零：F 要含 2 且恰為 258、1026、4098、16386 之一。',
                '* C+1384 零：F=258 且 P 首鍵等於 L+1420；或 F=8194、16386 且 P 首鍵為 4。',
                '* `526CE0` 此處沒有這組篩選。`pick-filters` 的 area 只表示到距離段，還未查本機、隊別或任何回傳。',
            ],
            [
                '## 4:10 的片尾也不是撿球通知',
                '',
                '取[原例](../movement.md) K=2。若尚是 `4:10`，`4DE802` 查 `ORIGIN`，不是沿著上一輪速度續跑。若 C 收到[符合條件的 AnimEnd](pick-events.md)，`52F6F1 → 4DE840` 先寫 C+2160=1；無方向交 `52CF00(1,19)` 和 v99(1)，有方向交 v108(…,2,25)。後者正好能避開 [C+2160=0 那道門](step-apply.md)。若未再變組，同輪才有機會測普通取球。',
                '',
                '另一人的 `29:1` 即使收到同名片尾，這裡 `526860` 限號 6/7。見[按下／放開 W 的另一條路](pick-box.md)。`pick-after-hit` 僅列這兩對碼與片尾，不用幀數硬推這時 C 的位置。',
            ],
        ],
        check,
    )
