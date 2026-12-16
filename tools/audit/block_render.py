"""Only the drawing block notifications. Interleave them with a drawing release and one V.v23 at a time."""

from itertools import product
from typing import NamedTuple

from block_apply import receive
from block_clips import MARKS, picture, times
from block_notices import event
from block_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_pool import lookup
from jumper_view import release, view
from opening_probe import census, string
from passing_probe import hx, indexed, slots
from pick_view import RENDER_BALL
from step_probe import reals
from step_render import D

TABLES = {
    'block-d-event': 'atom match D7008 D6896 haveV site lookup link effect mode V1916 V1996 V2000 V2060 V2124',
    'block-relink': 'order atom D6896 V2124 mode found first second D2drop shootGate actor V1812 V1904 solution after2124',
    'block-lag': 'no list value cPrevious dPrevious lag Vfirst Cstep Dstep step B1272 J Dnames Vprior V1812 mode V1916 atoms source v18 after1812 after1904 after1916 after2124',
}
SITES = {'BlockOut': 0x91BAD3, 'BlockIn': 0x91BB1A, 'CatchIn': 0x91BB61}


class Cue(NamedTuple):
    pc: int | None = None
    lookup: bool = False
    connect: bool = False
    save: bool = False
    lock: bool = False


def notice(atom, flag, *, exists=True, blocked=False, matching=True):
    if not matching or blocked:
        return Cue()
    pc = SITES.get(atom)
    if atom not in ('BlockIn', 'CatchIn') or not flag:
        return Cue(pc)
    if not exists:
        return Cue(pc, True)
    return Cue(pc, True, True, atom == 'BlockIn', atom == 'CatchIn')


class View(NamedTuple):
    actor: int = 2
    mode: int = 0
    has: bool = False
    lock: bool = False


def link(v, q):
    return View(7, 0, False, v.lock or q.lock) if q.connect else v


def cross(first, atom, flag, locked, mode, found=True):
    """Two D callbacks, no V step in between. D2+6872 initially valid, D2 in 11:1."""
    q = notice(atom, flag)
    v = View(2, mode, mode == 2, locked)
    before = link(v, q) if first else v
    answer = release(True, before.mode, before.lock, False, found, before.actor)
    after = before._replace(mode=answer.mode, has=found if answer.start else before.has)
    final = after if first else link(after, q)
    return before, answer, final


def lagged(item, cn, dn, delay, first, value, hit):
    """B starts in 3, V just started mode 2. Ignore V+2116/2088 arms, all other Ds and any intervening J."""
    require(delay >= 0 and cn > 0 and dn > 0 and hit in ('BlockIn', 'CatchIn'), 'one contact')
    # C first advance = 1. D advances the previous slot, THEN takes J.
    contact = 1 + delay + dn
    v = View(2, 2, True)
    time = 0.0
    for j in range(1, max(contact, cn) + 2):
        state = 3 if j < cn else 2 if hit == 'BlockIn' else 1
        q = notice(hit if j == contact else '', value)
        used = v if first else link(v, q)
        result = view(item if used.has else None, 13, state, used.mode, time, mirror=True)
        time = result.now
        choice = result.choice
        out = used._replace(mode=choice.mode)
        if first:
            out = link(out, q)
        yield (
            j,
            state,
            int(j == 1 + delay),
            hit if j == contact else '',
            v.mode,
            used.actor,
            used.mode,
            int(used.has),
            csv(result.names),
            choice.source,
            hx(choice.via),
            out.actor,
            out.mode,
            int(out.has),
            int(out.lock),
        )
        v = out


def verify(c):
    slots(c, D, {23: 0x919710, 25: 0x91B7D0})
    slots(c, RENDER_BALL, {18: 0xB47E40, 23: 0x914780})
    require(indexed(c, 0x91AC30, 18) == 0x919B7C, 'drawing 19')
    require(
        [string(c, p) for p in (0x91BA96, 0x91BADD, 0x91BB24, 0x925859, 0x92594D, 0x91555A)]
        == [*SITES, 'FSB_eff_02', 'FSB_eff_02', 'BALL'],
        'render strings',
    )
    census(
        c,
        {
            0x9257E0: (0x91BAD3,),
            0x9257F0: (0x91BB1A,),
            0x9258E0: (0x91BB61,),
            0x915E80: (0x92588D,),
            0x915BB0: (0x92523B,),
        },
    )
    instructions(
        c,
        {
            0x9198AE: 'call 0xb8ff30',
            0x9198BF: 'add eax, 0x4d0',
            0x9199F5: 'add edi, 0x1adc',
            0x9199FB: 'mov ecx, 0x10',
            0x919A00: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x919A0F: 'cmp dword ptr [edx + 0x1ae0], 1',
            0x919A1E: 'cmp dword ptr [eax + 0x1ad8], 0',
            0x919A27: 'push 1',
            0x919A35: 'call 0x916510',
            0x91651D: 'mov byte ptr [eax + 0x84d], cl',
            0x919A40: 'mov eax, dword ptr [edx + 0x1ae0]',
            0x919A6E: 'jmp dword ptr [edx*4 + 0x91ac30]',
            0x919B82: 'call 0x921e00',
            0x919B8D: 'mov dword ptr [eax + 0x1b94], 0xffffffff',
            0x921E2E: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x9223F3: 'mov byte ptr [eax + 0x1b44], 1',
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B823: 'jmp 0x91e230',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B83B: 'je 0x91e230',
            0x91BACB: 'je 0x91badd',
            0x91BAD3: 'call 0x9257e0',
            0x91BAD8: 'jmp 0x91bc38',
            0x91BB12: 'je 0x91bb24',
            0x91BB1A: 'call 0x9257f0',
            0x91BB59: 'je 0x91bb6b',
            0x91BB61: 'call 0x9258e0',
            0x9257E0: 'push ebp',
            0x9257E1: 'mov ebp, esp',
            0x9257E3: 'push ecx',
            0x9257E4: 'mov dword ptr [ebp - 4], ecx',
            0x9257E7: 'mov esp, ebp',
            0x9257E9: 'pop ebp',
            0x9257EA: 'ret',
            0x9257FC: 'cmp dword ptr [eax + 0x1af0], 0',
            0x925803: 'je 0x925892',
            0x92580C: 'call 0x9251f0',
            0x925814: 'cmp dword ptr [ecx + 0x1ad8], 0',
            0x92581B: 'je 0x925892',
            0x92585E: 'call 0x445920',
            0x925872: 'mov edx, dword ptr [eax + 0x5c]',
            0x925875: 'call edx',
            0x92587B: 'fld dword ptr [0x1079ee4]',
            0x92588D: 'call 0x915e80',
            0x9258EC: 'cmp dword ptr [eax + 0x1af0], 0',
            0x9258F3: 'je 0x92599e',
            0x9258FC: 'call 0x9251f0',
            0x925904: 'cmp dword ptr [ecx + 0x1ad8], 0',
            0x92590B: 'je 0x92599e',
            0x925952: 'call 0x445920',
            0x925966: 'mov edx, dword ptr [eax + 0x5c]',
            0x925969: 'call edx',
            0x92596E: 'push 1',
            0x925979: 'call 0x915b70',
            0x92597E: 'push 0',
            0x925989: 'call 0x9163b0',
            0x92598E: 'push 0',
            0x925999: 'call 0x9168d0',
            0x925214: 'call 0x57f3b0',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x92521C: 'mov dword ptr [ecx + 0x1ad8], eax',
            0x925225: 'cmp dword ptr [edx + 0x1ad8], 0',
            0x92523B: 'call 0x915bb0',
            0x915BBD: 'mov dword ptr [eax + 0x714], ecx',
            0x915E8A: 'mov dword ptr [eax + 0x770], 0',
            0x915E99: 'fstp dword ptr [ecx + 0x80c]',
            0x915EA5: 'mov ecx, dword ptr [eax + 0x714]',
            0x915EAB: 'mov dword ptr [edx + 0x7cc], ecx',
            0x915EB7: 'fstp dword ptr [edx + 0x7d0]',
            0x915EC0: 'add eax, 0xc',
            0x915EC6: 'add ecx, 0x7d4',
            0x915EDF: 'mov dword ptr [ecx + 0x77c], 0',
            0x915B7D: 'mov byte ptr [eax + 0x84c], cl',
            0x9163B7: 'cmp dword ptr [ebp + 8], 1',
            0x9163BB: 'jne 0x9163de',
            0x9163E1: 'mov dword ptr [eax + 0x770], 0',
            0x9168DD: 'mov dword ptr [eax + 0x77c], ecx',
        },
    )
    instructions(
        c,
        {
            0x91B9B7: 'call 0x925330',
            0x92533C: 'cmp dword ptr [eax + 0x1ae0], 0xb',
            0x92534F: 'cmp edx, 0x8f',
            0x925355: 'jne 0x92536f',
            0x925372: 'cmp dword ptr [ecx + 0x1ad8], 0',
            0x925379: 'je 0x9254bb',
            0x925388: 'call 0x916390',
            0x925392: 'je 0x9254bb',
            0x91639C: 'cmp dword ptr [eax + 0x770], 0',
            0x9253A1: 'call 0x915b90',
            0x9253AB: 'jne 0x9254bb',
            0x915B9A: 'mov al, byte ptr [eax + 0x84c]',
            0x9254AE: 'call 0x915c30',
            0x9254B6: 'call 0x925250',
            0x92525A: 'mov dword ptr [eax + 0x1ad8], 0',
            0x915C5B: 'movzx ecx, byte ptr [eax + 0x818]',
            0x915C6D: 'cmp dword ptr [edx + 0x770], 0',
            0x915C7D: 'mov dword ptr [eax + 0x770], 2',
            0x915C8C: 'fstp dword ptr [ecx + 0x80c]',
            0x915C97: 'fstp dword ptr [edx + 0x810]',
            0x915CC6: 'call 0x5542e0',
            0x915CCE: 'mov dword ptr [ecx + 0x77c], eax',
            0x915CFE: 'mov ecx, dword ptr [eax + 0x714]',
            0x915D04: 'call 0xb3ae20',
            0x915D13: 'cmp dword ptr [ecx + 0x77c], 0',
            0x915D46: 'mov ecx, dword ptr [eax + 0x714]',
            0x915D4C: 'call 0xb3ae20',
            0x915D6F: 'call 0x5dde50',
            0x9147B4: 'movzx ecx, byte ptr [eax + 0x844]',
            0x91483E: 'movzx ecx, byte ptr [eax + 0x828]',
            0x914D18: 'fld dword ptr [ecx + 0x80c]',
            0x914D27: 'fstp dword ptr [edx + 0x80c]',
            0x914D33: 'fld dword ptr [eax + 0x810]',
            0x914D42: 'fstp dword ptr [ecx + 0x810]',
            0x914D4E: 'cmp dword ptr [edx + 0x77c], 0',
            0x914D55: 'je 0x9154d3',
            0x9154DF: 'cmp dword ptr [edx + 0x4f8], 2',
            0x9154EE: 'mov dword ptr [ecx + 0x770], 3',
            0x915535: 'call eax',
            0x915542: 'cmp dword ptr [ecx + 0x770], 0',
            0x915551: 'cmp dword ptr [edx + 0x714], 0',
            0x915599: 'mov ecx, dword ptr [ecx + 0x714]',
            0x91559F: 'call 0xb3ae20',
            0x9155B6: 'call edx',
            0x9155CA: 'cmp dword ptr [eax + 0x770], 2',
            0x9155D9: 'cmp dword ptr [ecx + 0x77c], 0',
            0x915605: 'call 0x5de030',
            0x915629: 'call eax',
            0x915633: 'mov dword ptr [ecx + 0x770], 3',
        },
    )
    reals(c, {0x92587B: single(0.1)})
    witnesses(
        c,
        {
            702492: 'switch ( *(_BYTE *)(this + 6889) )',
            702614: '*(_BYTE *)(this + 6980) = 1;',
            699247: 'if ( *((_BYTE *)this + 7008) == 0 && a2 == dword_11ED7B0 )',
            699309: 'v224 = sub_B323E0(&v346, "BlockOut");',
            699312: 'unknown_libname_383();',
            699319: 'sub_9257F0(v172);',
            699326: 'sub_9258E0(v172);',
            703826: '*(_DWORD *)(this + 6872) = result;',
            703828: 'heduleGroupBase *)sub_915BB0(*(_DWORD **)(this + 6872), this);',
            695970: '*(this + 453) = a2;',
            704038: 'if ( *((_DWORD *)this + 1724) != 0 )',
            704049: 'v8 = sub_445920((int)v2, "FSB_eff_02");',
            704060: 'ScheduleGroupBase *)sub_915E80(*((_DWORD *)v10 + 1718), 0.1f);',
            704104: 'result = sub_9251F0((int)v10);',
            704113: 'v8 = sub_445920((int)v2, "FSB_eff_02");',
            704124: 'sub_915B70(*((_BYTE **)v10 + 1718), 1);',
            704125: 'sub_9163B0(*((_DWORD **)v10 + 1718), 0);',
            704126: '::ScheduleGroupBase *)sub_9168D0(*((_DWORD **)v10 + 1718), 0);',
            696060: '*(_DWORD *)(this + 1904) = 0;',
            696062: '*(_DWORD *)(this + 1996) = *(_DWORD *)(this + 1812);',
            696063: '*(float *)(this + 2000) = a2;',
            696066: '*(_DWORD *)(this + 2004) = *(_DWORD *)(this + 12);',
            696070: '*(_DWORD *)(this + 1916) = 0;',
            695957: '*(this + 2124) = a2;',
            696248: '*(this + 476) = 0;',
            696458: '*(this + 479) = a2;',
            703893: 'result = sub_916390((_DWORD *)v11[1718]);',
            703896: 'result = sub_915B90((_BYTE *)v11[1718]);',
            703930: 'sub_915C30(v11[1718], v11[1727], v11[1728], v11[1729]);',
            703931: 'return (unsigned __int8)sub_925250(v11);',
        },
    )


def report(c, clips20, pool, record, check):
    verify(c)
    for name, m, b, flag, exists in product(MARKS, *(range(2),) * 4):
        q = notice(name, flag, exists=exists, matching=m, blocked=b)
        record(
            'block-d-event',
            name,
            m,
            b,
            flag,
            exists,
            hx(q.pc),
            int(q.lookup),
            int(q.connect),
            'FSB_eff_02' if q.connect else '',
            0 if q.connect else None,
            0 if q.connect else None,
            7 if q.save else None,
            '.1' if q.save else None,
            0 if q.save else None,
            1 if q.lock else None,
        )
    lines = table('誰先', 'D7 通知', 'D2 結果', 'D2 取 BALL', 'V+1812', '模式', '有解', '+2124')
    for first, name, flag, lock, mode, found in product(range(2), MARKS, range(2), range(2), (0, 2), range(2)):
        v, a, out = cross(first, name, flag, lock, mode, found)
        who = 7 if first else 2
        record(
            'block-relink',
            who,
            name,
            flag,
            lock,
            mode,
            found,
            v.actor,
            v.mode,
            int(a.drop),
            a.gate,
            a.actor,
            *out[:2],
            int(out.has),
            int(out.lock),
        )
        if flag and not lock and not mode and found and name in ('BlockIn', 'CatchIn'):
            lines.append(row(who, name, a.gate, a.actor or '—', *out[:2], int(out.has), int(out.lock)))
    item = lookup(pool, 13, True, 0)
    rows = table('號:值', '清單', 'V 先', 'C 改球步', 'D 接步', '當步 B', 'V 當步取位', '步末模式', '下步取位')
    for (n, v), tag, cp, dp, delay, first in product(
        ((8, 1), (9, 1), (10, 2), (4, 3), (17, 8)), ('M', 'F'), range(2), range(2), range(2), range(2)
    ):
        j = receive(n, v)
        hit = 'BlockIn' if v in (1, 2) else 'CatchIn'
        trigger = 'BlockOut' if v == 1 else hit
        require(event((19, n), trigger, j.me).queue == (2 if v in (1, 2) else 1), 'one logical transition')
        cn = times(clips20.logic[n, tag], cp)[MARKS.index(trigger)]
        dn = picture(n, clips20.drawing[n, tag], dp)[MARKS.index(hit)]
        seq = list(lagged(item, cn, dn, delay, first, j.history, hit))
        contact = 1 + delay + dn
        for args in seq:
            record('block-lag', n, tag, v, cp, dp, delay, first, cn, contact, *args)
        if cp and dp and not delay and (tag == 'M' or n == 8) and (not first or n in (8, 4)):
            i = seq[contact - 1]
            rows.append(row(f'{n}:{v}', tag, first, cn, contact, i[1], i[9], i[12], seq[contact][9]))
    document(
        'render',
        '畫面球接到 7，為什麼還跟地上的球走？',
        [
            [
                '`D.v23` 先推舊段，才從 C+1232 讀 J 到 D+6876。組 19、自己先前已連 V 時有 `919A35` 寫 V+2125=1，**不是重連**。`919B82 → 921E00` [選段](block-clips.md)、寫 D+6980=1。J+20 成了 D+6896。',
                '',
                '## 按名字再看這一欄',
                '',
                '`D.v25` 限 +7008 零且類型對。`BlockOut` 的 `91BAD3 → 9257E0` 只進出函式。這裡沒有 `BlockOk` 的對等臂。**BlockIn 和 CatchIn 都要 +6896 非零**：`9251F0` 取 M+176 放 D+6872，非空則把 D 寫 V+1812，兩者都試 [FSB_eff_02](pick-history.md)，但接下來不同。',
                '',
                '* `BlockIn` 的 `915E80` 清 V+1904、+2060、+1916；+1996 備的是**已換過的** +1812，+2000=.1f，+2004 抄 V+12 三值。',
                '* `CatchIn` 用 `915B70(1)` 置 V+2124；`9163B0(0)` 清 +1904，`9168D0(0)` 清 +1916。沒有上面那份備份。**兩條都沒清 +2064。** `block-d-event` 空欄是不寫；+1996 的 7 指 D7。',
            ],
            [
                '## 和 D2 的 ShootOut 只交換先後',
                '',
                '給當時的 D2 `11:1`，仍連 V、V+1812 指 D2，+1904、+2124、+2072 都零；D7+6896=1，V 存在、查解有結果。中間無其他改寫，這是**兩個通知的條件試算**，沒斷定一定同時。',
                *lines,
                '',
                '先有 `BlockIn`，`D2` 可在 [915C30](jumper-view.md) 用 **D7** 的 BALL 啟動。先有 `CatchIn`，+2124 擋在外面，連 `925250` 都不呼。若 D2 先啟動，這兩個通知又都能清解。`block-relink` 的 first / second 是到 D2 通知前的連向／模式。',
            ],
            [
                '## V 選點時再看 B',
                '',
                '另給步 1 開始前 B=3，V 已連 2、模式 2、有 13:success:0、+2064 與 +2124 零。每步 .125，C 首推為 1，當步已消化球待辦。D 在第 1+lag 步推**原來**一段後才取 J。按下表捕捉一次 D 的連結，假設其餘段與角色沒另改球。下表 lag=0、有舊段；V 先指先於 D。',
                *rows,
                '',
                '`block-lag` 只列 D 的連結鍵；普通 V 路 +2116/+2088 零。`914D4E` 的解還在才掃事件，`9154DF` 若 B=2 直接用 B+1212 並寫模式 3，優先於剛重連的 D。非 2、模式 0、有連結才用該 D 的 BALL。**+1812 指向誰，不等於 V 這一步就用誰**。可能的二次取位另見 [繪圖球](pick-view.md)。',
            ],
        ],
        check,
    )
