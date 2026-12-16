"""Two slot clocks and the ordinary 11:3 ending. A tick is not an index into a SAP."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_probe import RELEASE, document
from jumper_route import follow
from opening_probe import census, string
from passing_probe import CHAR, hx, indexed, slots
from pick_notices import at, sweep
from releases import mapping
from steal_probe import number
from step_apply import apply
from step_render import D
from step_spatial import FILE

TABLES = {
    'jumper-notices': 'list previous dt start slope20 slope24 threshold ShootOut AnimEnd',
    'jumper-ticks': 'list previous dt step old transition positiveDt probe end notices',
    'jumper-shift': 'list dt Cprev Dprev lag Cshoot Dshoot delta Cend Dend',
    'jumper-dispatch': 'object type blocked atom group no site',
    'jumper-end': 'local v83 path changeVA newGroup newNo v108 v99 clear1744 calls',
}


def dispatch(obj, kind, blocked, atom, group=11):
    """After slot notification. `blocked` is the D+7008 test or C's hold-name exception."""
    if not kind:
        return None
    if obj == 'D':
        return 0x91B9B7 if not blocked and atom == 'ShootOut' and group == 11 else None
    require(obj == 'C', 'C or D')
    if atom == 'ShootOut':
        return 0x52F96C if group in (11, 12) else None
    return 0x52F5B4 if atom == 'AnimEnd' and not blocked and group in (11, 12) else None


class Timing(NamedTuple):
    shoot: int
    end: int


def timing(clip, previous, dt, blend=0.1):
    _, ticks = sweep(clip, previous, dt, blend)
    step = at(ticks, 'ShootOut')
    require(step is not None and at(ticks, 'AnimEnd') == len(ticks), '11:3 notices')
    return Timing(step, len(ticks))


def align(c, d, lag):
    """Step 1 is the first C step on 11:3, not the step when 2 pressed D."""
    return c.shoot, d.shoot + lag, d.shoot + lag - c.shoot, c.end, d.end + lag


def finish(moving):
    # Even the running path first writes 2:25. v108 is not entered in group 11.
    if moving:
        path, _, g, n = apply(2, 25, 2, 2, 1, 2, 25)
        return path, 0x4E8779, g, n, 0x4E87C5, None
    return '直寫', 0x4E8971, 1, 19, None, 0x4E898C


def ending(c, local, moving):
    # C+1384=1, player found, 11:3 in both pairs. K=2 skips the group-36 look-up.
    take = {0x4E708A, 0x4E7B12, 0x4E7D14, 0x4E854A, 0x4E855E, 0x4E81D3 if local else 0x4E811B}
    if not moving:
        take.update((0x4E8732, 0x4E87D9))
    steps = follow(c.asm(0x4E6EB0), 0x4E6EB0, 0x4E899E, take)
    path = list(steps)
    require(path[-1][0] == 0x4E8994, 'tail clear')
    calls = [p for p, op, _, _ in path if op == 'call']
    expected = [0x4E6EC9, 0x4E6F05, 0x4E6F27, 0x4E6F3E, 0x4E7B08, 0x4E8102, 0x4E8111]
    if local:
        expected += [0x4E813E, 0x4E8172, 0x4E81B2]
    expected += [0x4E872B]
    expected += [0x4E8742, 0x4E876D, 0x4E8779, 0x4E87C5] if moving else [0x4E8962, 0x4E8971, 0x4E898C]
    require(calls == expected, 'end path')
    return calls


def verify(c):
    slots(
        c,
        CHAR,
        {23: 0xB40EC0, 25: 0x52EF50, 26: 0xB40A80, 62: 0x484EC0, 83: 0x4D44F0, 99: 0x49B900, 108: 0x4DB330},
    )
    slots(c, D, {23: 0x919710, 25: 0x91B7D0, 26: 0xB40A80})
    census(c, {RELEASE: (0x52F96C,), 0x4E6EB0: (0x52F5B4,)})
    require(3 not in mapping(c) and indexed(c, 0x5346F4, 10, 0x534774) == 0x52F5AE, '11:3 end')
    require(string(c, 0x52F8DF) == string(c, 0x91B94F) == 'ShootOut', 'ShootOut')
    require(all(string(c, p) == 'AnimEnd' for p in (0x52F002, 0x52F206, 0x52F391)), 'AnimEnd')
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x9198AE: 'call 0xb8ff30',
            0x9198BF: 'add eax, 0x4d0',
            0xB41347: 'call edx',
            0xB4147C: 'call eax',
            0x52EF9B: 'cmp eax, dword ptr [0x11ed7b0]',
            0x52EFCD: 'cmp dword ptr [ecx + 0x5dc], 0x1f',
            0x52F1AD: 'cmp dword ptr [eax + 0x5dc], 0x36',
            0x52F1B4: 'jne 0x52f391',
            0x52F3D1: 'cmp eax, dword ptr [edx]',
            0x52F40F: 'setne al',
            0x52F46F: 'je 0x52f779',
            0x52F48A: 'mov byte ptr [ecx + 0x760], 1',
            0x52F4FA: 'call eax',
            0x52F506: 'mov byte ptr [ecx + 0x770], 0',
            0x52F513: 'mov eax, dword ptr [edx + 0x5dc]',
            0x52F525: 'sub ecx, 1',
            0x52F541: 'movzx eax, byte ptr [edx + 0x534774]',
            0x52F548: 'jmp dword ptr [eax*4 + 0x5346f4]',
            0x52F5B9: 'jmp 0x52f769',
            0x52F76F: 'call 0x52d7c0',
            0x52F900: 'cmp eax, dword ptr [edx]',
            0x52F914: 'je 0x52f983',
            0x52F93D: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x52F949: 'cmp dword ptr [ebp - 0x657c], 0xb',
            0x52F950: 'jl 0x52f97e',
            0x52F952: 'cmp dword ptr [ebp - 0x657c], 0xc',
            0x52F959: 'jle 0x52f966',
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B823: 'jmp 0x91e230',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B83B: 'je 0x91e230',
            0x91B970: 'cmp edx, dword ptr [ecx]',
            0x91B984: 'je 0x91b9c1',
            0x91B98C: 'cmp dword ptr [edx + 0x1ae0], 0x12',
            0x91B993: 'jne 0x91b9b1',
            0x91B9B7: 'call 0x925330',
        },
    )
    instructions(
        c,
        {
            0x4E6F32: 'cmp dword ptr [ecx + 0x568], 1',
            0x4E7087: 'cmp edx, 0x4f',
            0x4E7B08: 'call 0x53ec60',
            0x53EC6C: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x53EC84: 'call 0x43e160',
            0x53EC8C: 'cmp eax, -1',
            0x4E7D11: 'cmp ecx, 0x4a',
            0x4E8111: 'call 0x5813c0',
            0x4E818C: 'cmp dword ptr [ebp - 0xec], 0',
            0x4E81CC: 'cmp dword ptr [ebp - 0xf4], 1',
            0x4E82AC: 'movzx eax, byte ptr [edx + 0x6ca]',
            0x4E82F3: 'call 0x5d8dd0',
            0x4E8557: 'cmp dword ptr [edx + 0x5f4], 0xc',
            0x4E8725: 'mov edx, dword ptr [eax + 0x14c]',
            0x4E8732: 'je 0x4e87cc',
            0x4E8742: 'call 0x52d1a0',
            0x4E876F: 'push 0x19',
            0x4E8771: 'push 2',
            0x4E8779: 'call 0x52cf00',
            0x4E877E: 'push 0x19',
            0x4E8780: 'push 2',
            0x4E87BF: 'mov eax, dword ptr [edx + 0x1b0]',
            0x4E87C5: 'call eax',
            0x4E8962: 'call 0x52d1a0',
            0x4E8967: 'push 0x13',
            0x4E8969: 'push 1',
            0x4E8971: 'call 0x52cf00',
            0x4E8976: 'push 1',
            0x4E8986: 'mov eax, dword ptr [edx + 0x18c]',
            0x4E898C: 'call eax',
            0x4E8994: 'mov dword ptr [ecx + 0x6d0], 0',
            0x52D1AD: 'mov dword ptr [eax + 0x5f4], ecx',
            0x52D1B9: 'mov byte ptr [edx + 0x5f8], al',
        },
    )
    witnesses(
        c,
        {
            239591: 'if ( a5 == dword_11ED7B0 )',
            239597: '(*(_BYTE *)(a1 + 1509) == 12 || *(_BYTE *)(a1 + 1509) == 13) )',
            239645: 'if ( *(_DWORD *)(a1 + 1500) == 54',
            239695: 'v151 = sub_B323E0(&v232, "AnimEnd");',
            239760: 'sub_4E6EB0((float *)a1);',
            239889: 'v145 = sub_B323E0(&v220, "ShootOut");',
            239899: 'sub_4E6960(a1);',
            699247: 'if ( *((_BYTE *)this + 7008) == 0 && a2 == dword_11ED7B0 )',
            699273: 'v228 = sub_B323E0(&v354, "ShootOut");',
            699283: 'sub_925330(v172);',
            209419: 'if ( *((_DWORD *)this + 375) == 11 && sub_53EC60((int)this) )',
            209468: '*((_BYTE *)this + 1509) != 73 && *((_BYTE *)this + 1509) != 74',
            209476: '+ 4760) == 1)',
            209487: 'if ( *((_BYTE *)this + 1738) == 0 && v21 == 0 )',
            209491: 'if ( v18 == 36 && *(_DWORD *)(*((_DWORD *)this + 314) + 964) != 0 )',
            209537: '&& *((_DWORD *)this + 381) == 12',
            209561: '(*(_DWORD *)this + 332))(this, &v39) != 0',
            209608: 'sub_52D1A0((int)this, 0, 0);',
            209609: 'sub_52CF00((int)this, 1, 19);',
            209610: 'result = (*(int (__thiscall **)(float *, int))(*(_DWORD *)this + 396))(this, 1);',
        },
    )


def report(c, sc, play, record, check):
    verify(c)
    blend = single(sc.game_config[FILE].findtext('blendIn'))
    require(blend == single(0.1), 'D+6956')
    rows = table('dt', '有過渡', 'ShootOut 步', '步前', '步後', 'AnimEnd 步')
    for tag, clip in play.items():
        for dt in (0.0625, 0.125, 0.1, single(1 / 30)):
            times = []
            for p in range(2):
                w, ts = sweep(clip, p, dt, blend)
                q = timing(clip, p, dt, blend)
                times.append(q)
                key = tag, p, number(dt)
                record('jumper-notices', *key, *map(number, w[1:]), *q)
                for i, t in enumerate(ts, 1):
                    record('jumper-ticks', *key, i, *map(number, t[:4]), int(t.end), csv(t.notices))
                    if tag == 'M' and i == q.shoot:
                        rows.append(row(key[-1], p, i, number(t.old), number(t.probe), q.end))
            for a, b, lag in product(range(2), range(2), range(2)):
                record('jumper-shift', tag, number(dt), a, b, lag, *align(times[a], times[b], lag))
    for args in product(('C', 'D'), range(2), range(2), ('ShootOut', 'AnimEnd')):
        record('jumper-dispatch', *args, 11, 3, hx(dispatch(*args)))
    for local, moving in product(range(2), range(2)):
        f, pc, g, n, v, u = finish(moving)
        record(
            'jumper-end',
            local,
            moving,
            f,
            hx(pc),
            g,
            n,
            hx(v),
            hx(u),
            1,
            csv(map(hx, ending(c, local, moving))),
        )
    document(
        'notices',
        '第 15 鍵不是第 15 次更新',
        [
            [
                '## 從新槽第一次推進起算',
                '',
                '沿用[負起步與終點](passing-notices.md)；各 [42 格](jumper-play.md)、速 1、零起始偏移，.1f 或 `blendIn`，原槽無段或前提不合就沒過渡。`B41347` 通知鍵，`B4147C` 是到終點的另一次通知。男女算出相同。沒有讀 1007 的時間。',
                *rows,
                '',
                '在 .125 無過渡的第 4 步，進度與原檔比例單精度**恰相等**，通知已成立。`jumper-shift` 用 C 第一步為 1，D 第一步在 1+lag。正差表示 D 晚。D 的 +7008 必須零；兩邊都要類別相符。`jumper-dispatch` 只記 11:3 所問的三個點，blocked 在 C 表示同名 HOLD、D 是 +7008。',
                '* `52F8DF` 看 `ShootOut`，依**當前**組 11 → `52F96C` [邏輯釋球](jumper-release.md)。D 的 `91B94F` 經 `91B9B7` → `925330` [另問 V](jumper-view.md)。這三個點不是三份出手。',
            ],
            [
                '## AnimEnd 在球飛完之前也能到',
                '',
                'C 的前兩個比較限組 31、54。到第三個，排除 `B_STAND_HOLD_1`，置 +1888，先試播 HOLD、清 +1904；按組跳表 `52F5B4 → 4E6EB0`。假設 P 可取、預定仍 11:3、K=2，`53EC60` 假，非 73/74，**連查 1738 的那一臂都沒進去**（local 在 `4E81D3` 跳出，非 local 在 `4E811B` 已跳）。K=0/1 還要看等號、鍵、旗及 36，不外推。',
                '* `4E872B` 問 v83。有方向先清預定，先改 **2:25** 再 v108，不能當從 11 進 v108 的[排入](step-apply.md)。無方向清預定後改 **1:19**，v99(1)。`jumper-end` 核兩側路徑的指令及呼叫點，均清 +1744，回去仍有 `52F76F`。',
                '* 這是當次交接，不是保證下一步仍停在該組。下文假設無待辦、無其他改動，片尾本身不撤掉 [C+1738](jumper-expiry.md)。',
            ],
        ],
        check,
    )
