"""SnSteal is independent of the J flag. SnTouch and SnCatch in these two groups are not."""

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import string
from passing_probe import hx, slots
from steal_apply import KNOWN, action
from steal_history import flagged
from steal_probe import document
from step_render import D

TABLES = {
    'steal-sounds': 'name compareVA key callVA requireFlag path format hz channels bits dataBytes',
    'steal-listen': 'group no list J20 ordinal name found key callVA',
    'steal-cues': 'no value selfNo targetNo parity D6896 selfKeys otherKeys',
}
# For these groups only, with an active display actor and the event class matched.
CUES = {
    'SnTouch': (0x91BCB0, 23, 0x91BD0C),
    'SnCatch': (0x91BD11, 8, 0x91BDF4),
    'SnSkid': (0x91C612, 22, 0x91C66E),
    'SnLanding': (0x91C678, 12, 0x91C6D4),
    'SnSteal': (0x91C6DE, 28, 0x91C73A),
    'SnJump': (0x91C7AA, 30, 0x91C806),
    'SnHoldback': (0x91C8DC, 33, 0x91C938),
}
CONDITIONAL = ('SnTouch', 'SnCatch')


def sound(atom, flag):
    if atom not in CUES or not flag and atom in CONDITIONAL:
        return None
    return CUES[atom][1]


def keys(q, flag):
    return tuple(x for e in q.events if (x := sound(e.name, flag)) is not None)


def verify(c):
    slots(c, D, {25: 0x91B7D0})
    for name, (push, key, call) in CUES.items():
        require(string(c, push) == name, name)
        instructions(
            c,
            {
                push + 11: 'call 0xb323e0',
                call - 37: 'push 0',
                call - 35: f'push {key:#x}' if key >= 10 else f'push {key}',
                call - 7: 'mov eax, dword ptr [edx + 0x18]',
                call - 4: 'call eax',
                call - 2: 'mov ecx, eax',
                call: 'call 0x55f230',
            },
        )
    instructions(
        c,
        {
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B821: 'je 0x91b828',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B83B: 'je 0x91e230',
            0x91BC3E: 'cmp dword ptr [ecx + 0x1af0], 0',
            0x91BC45: 'je 0x91bd11',
            0x91BCD1: 'cmp edx, dword ptr [ecx]',
            0x91BCE5: 'je 0x91bd11',
            0x91BD32: 'cmp edx, dword ptr [ecx]',
            0x91BD46: 'je 0x91bdf9',
            0x91BD52: 'cmp dword ptr [edx + 0x1ae0], 7',
            0x91BD59: 'jne 0x91bdc0',
            0x91BDC6: 'cmp dword ptr [ecx + 0x1af0], 0',
            0x91BDCD: 'je 0x91bdf9',
            0x91C633: 'cmp edx, dword ptr [ecx]',
            0x91C647: 'je 0x91c678',
            0x91C699: 'cmp edx, dword ptr [ecx]',
            0x91C6AD: 'je 0x91c6de',
            0x91C6FF: 'cmp edx, dword ptr [ecx]',
            0x91C713: 'je 0x91c744',
            0x91C71F: 'mov eax, dword ptr [edx + 0x764]',
            0x91C72B: 'mov ecx, dword ptr [ecx + 0x764]',
            0x91C7CB: 'cmp edx, dword ptr [ecx]',
            0x91C7DF: 'je 0x91c810',
            0x91C8FD: 'cmp edx, dword ptr [ecx]',
            0x91C911: 'je 0x91c942',
            0x55F23C: 'movzx ecx, byte ptr [eax + 0x230]',
            0x55F245: 'je 0x55f289',
            0x55F247: 'cmp dword ptr [ebp + 0xc], 0',
            0x55F24B: 'je 0x55f26c',
            0x55F26C: 'push 1',
            0x55F275: 'add ecx, 0x1e4',
            0x55F27B: 'call 0x562340',
            0x55F283: 'call dword ptr [0x106d97c]',
        },
    )
    witnesses(
        c,
        {
            699356: 'if ( *((_DWORD *)v172 + 1724) != 0 )',
            699368: 'v217 = sub_B323E0(&v332, "SnTouch");',
            699374: 'sub_55F230(v5, 23, 0);',
            699378: 'v216 = sub_B323E0(&v330, "SnCatch");',
            699381: '_BYTE *)v172 + 6889) == 10 || *((_BYTE *)v172 + 6889) == 11) )',
            699391: 'else if ( *((_DWORD *)v172 + 1724) != 0 )',
            699396: 'sub_55F230(v7, 8, 0);',
            699631: 'v209 = sub_B323E0(&v308, "SnSkid");',
            699637: 'sub_55F230(v37, 22, 0);',
            699641: 'v208 = sub_B323E0(&v306, "SnLanding");',
            699647: 'sub_55F230(v38, 12, 0);',
            699651: 'v207 = sub_B323E0(&v304, "SnSteal");',
            699657: 'sub_55F230(v39, 28, 0);',
            699671: 'v205 = sub_B323E0(&v300, "SnJump");',
            699677: 'sub_55F230(v41, 30, 0);',
            699701: 'v202 = sub_B323E0(&v294, "SnHoldback");',
            699707: 'sub_55F230(v44, 33, 0);',
            263321: 'if ( *(_BYTE *)(this + 560) != 0 )',
            263330: 'v5 = sub_562340((int **)(this + 484), &a2);',
            263331: 'return AIL_quick_play(*v5, 1);',
        },
    )


def report(c, sc, steal_clips, pick_handles, record, check):
    verify(c)
    require({e.name for q in steal_clips.values() for e in q.events} == set(CUES) | {'StealIn'}, 'sound labels')
    rows = table('事件', '比名用字串', '55F230 呼址', '要旗', '鍵', '檔', '資料 bytes')
    for name, (push, key, call) in CUES.items():
        path = pick_handles[key]
        meta = sc.audio_files[path]
        flag = int(name in CONDITIONAL)
        record(
            'steal-sounds',
            name,
            hx(push),
            key,
            hx(call),
            flag,
            path,
            meta.container,
            meta.hz,
            meta.channels,
            meta.bits,
            meta.data_bytes,
        )
        rows.append(row(name, hx(push), hx(call), flag, key, path, meta.data_bytes))
    for (g, n, tag), q in steal_clips.items():
        for flag in range(2):
            for i, e in enumerate(q.events):
                key = sound(e.name, flag)
                record(
                    'steal-listen',
                    g,
                    n,
                    tag,
                    flag,
                    i,
                    e.name,
                    int(key is not None),
                    key,
                    hx(CUES[e.name][2]) if key is not None else None,
                )
    pair = table('號、值', '自己', '旗', '聲音鍵（檔序）', '對方', '對方聲音鍵')
    for n, values in KNOWN.items():
        for v in values:
            a = action(n, v)
            for parity in (None, 0, 1) if a.name == '未中' else (None,):
                a = action(n, v, parity)
                flag = flagged(21, v)
                x, y = (
                    csv(keys(steal_clips[21, a.no, 'M'], flag)),
                    csv(keys(steal_clips[22, a.other, 'M'], 0)) if a.other else '',
                )
                record('steal-cues', n, v, a.no, a.other, parity, flag, x, y)
                if parity is None and (n, v) in ((1, 0), (1, 1), (1, 3), (6, 1), (3, 1), (9, 5)):
                    pair.append(
                        row(
                            f'{n}、{v}',
                            f'21:{a.no}',
                            flag,
                            x or '—',
                            f'22:{a.other}' if a.other else '—',
                            y or '—',
                        )
                    )
    document(
        'sounds',
        '聽到 SnSteal 能證明換手嗎？',
        [
            [
                '## D.v25 的七個聲音名',
                '',
                '不能。沿 [SnBounce](step-bounce.md) 的同一個 `91B7D0`，D+7008 要零、事件類別要符。只限 21 和 22；`SnCatch` 另有組 7 特例，這裡不走。旗指 **D+6896**，來自 [J+20](steal-history.md)。',
                *rows,
                '',
                '重用 [54 鍵載入表](pick-render.md) 的實際讀值，七個路徑皆有散檔。呼 `55F230(鍵,0)` 後仍要物件 +560 開，才從 +484 取 handle 交 `AIL_quick_play(handle,1)`；不把有檔當成一定播出。',
            ],
            [
                '## 假定標記都收到，未中不重選',
                '',
                '用 M 段，不跨演員排序。`steal-listen` 也列 F 和假設旗值相反的對照。',
                *pair,
                '',
                '21:1、2、6 的 `SnSteal` 都不必有旗；`SnCatch` 和 `SnTouch` 則都要，與 [StealIn](steal-event.md) 的授球判斷完全不同。號 9 的段含 `SnTouch`，但值 5…7 寫的旗為零。反過來，21:3 即使授球，這段也沒有一個 Sn 標記。',
            ],
        ],
        check,
    )
