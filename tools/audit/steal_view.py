"""J dispatch, D.v25 relinking, and V.v23 sampling can contradict the apparent owner."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import census, string
from passing_probe import hx, slots
from pick_view import RENDER_BALL, source
from steal_apply import KNOWN, action
from steal_event import event
from steal_history import flagged
from steal_probe import document
from step_probe import reals
from step_render import D

TABLES = {
    'steal-link': 'moment group no D6896 oldLink write2125 write2124 linkVA resetVA write1904 write2060 backup1812 write1952 position1956',
    'steal-visual': 'no value motion other D6896 Jactor DstealIn Dactor Capplied Cnotice B1272 V1812 source VA after1904',
    'steal-diverge': 'no value motion other StealIn Capplied Cnotice DfromJ DfromEvent',
}


class Write(NamedTuple):
    previous: int | None = None
    clear: int | None = None
    link: int | None = None
    reset: int | None = None
    archive: bool = False


def visual(when, pair, flag, linked):
    """Assume M+176 present; return writes only. D+6872 may already point at it."""
    require(pair[0] in (21, 22) and when in ('J', 'StealIn'), 'visual site')
    if when == 'StealIn':
        return Write(None, None, 0x926C86, 0x926C96) if flag else Write()
    old = 1 if linked else None
    if pair == (21, 1):
        return Write(old, None, 0x9224FF, 0x92250D, True)
    if pair == (22, 2):
        return Write(old, 0 if linked else None, 0x922604, 0x922612, True)
    return Write(old, 0 if linked and pair[0] == 22 else None)


def actors(a, value, cue=True):
    """Only one of these two histories can relink on receipt for the scoped pairs."""
    writes = []
    if a.other and visual('J', (22, a.other), 0, True).link:
        writes.append(2)
    flag = flagged(21, value)
    if visual('J', (21, a.no), flag, False).link:
        writes.append(7)
    require(len(writes) <= 1, 'J order matters')
    later = cue and visual('StealIn', (21, a.no), flag, bool(writes)).link
    return next(iter(writes), None), 7 if later else None


def verify(c):
    slots(c, D, {23: 0x919710, 25: 0x91B7D0})
    slots(c, RENDER_BALL, {23: 0x914780})
    require(string(c, 0x91B9C1) == 'StealIn' and string(c, 0x91555A) == 'BALL', 'V comparison')
    census(c, {0x926C70: (0x91B9FE,), 0x9164A0: (0x92250D, 0x922612)})
    reals(c, {0x9164D4: 0.5})
    instructions(
        c,
        {
            0x919A0F: 'cmp dword ptr [edx + 0x1ae0], 1',
            0x919A16: 'je 0x919a3a',
            0x919A1E: 'cmp dword ptr [eax + 0x1ad8], 0',
            0x919A25: 'je 0x919a3a',
            0x919A27: 'push 1',
            0x919A35: 'call 0x916510',
            0x91651D: 'mov byte ptr [eax + 0x84d], cl',
            0x9224EB: 'mov cl, byte ptr [eax + 0x1ae9]',
            0x9224F4: 'cmp byte ptr [ebp - 0x38], 1',
            0x9224F8: 'je 0x9224fc',
            0x9224FA: 'jmp 0x922512',
            0x9224FF: 'call 0x9251f0',
            0x922507: 'mov ecx, dword ptr [edx + 0x1ad8]',
            0x92250D: 'call 0x9164a0',
            0x92257B: 'cmp dword ptr [eax + 0x1ad8], 0',
            0x922582: 'je 0x922594',
            0x922584: 'push 0',
            0x922589: 'mov ecx, dword ptr [ecx + 0x1ad8]',
            0x92258F: 'call 0x915b70',
            0x915B7D: 'mov byte ptr [eax + 0x84c], cl',
            0x9225F0: 'mov dl, byte ptr [ecx + 0x1ae9]',
            0x9225F9: 'cmp byte ptr [ebp - 0x38], 2',
            0x9225FD: 'je 0x922601',
            0x9225FF: 'jmp 0x922617',
            0x922604: 'call 0x9251f0',
            0x92260C: 'mov ecx, dword ptr [eax + 0x1ad8]',
            0x922612: 'call 0x9164a0',
            0x925203: 'mov eax, dword ptr [edx + 0x764]',
            0x92520D: 'mov eax, dword ptr [edx + 0x30]',
            0x925210: 'call eax',
            0x925214: 'call 0x57f3b0',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x92521C: 'mov dword ptr [ecx + 0x1ad8], eax',
            0x925225: 'cmp dword ptr [edx + 0x1ad8], 0',
            0x92522C: 'je 0x925240',
            0x925231: 'push eax',
            0x925235: 'mov ecx, dword ptr [ecx + 0x1ad8]',
            0x92523B: 'call 0x915bb0',
            0x915BBD: 'mov dword ptr [eax + 0x714], ecx',
            0x9164AA: 'mov dword ptr [eax + 0x770], 0',
            0x9164B7: 'fldz',
            0x9164B9: 'fstp dword ptr [ecx + 0x80c]',
            0x9164C5: 'mov ecx, dword ptr [eax + 0x714]',
            0x9164CB: 'mov dword ptr [edx + 0x79c], ecx',
            0x9164D4: 'fld dword ptr [0x107a8e8]',
            0x9164DA: 'fstp dword ptr [edx + 0x7a0]',
            0x9164E3: 'add eax, 0xc',
            0x9164E9: 'add ecx, 0x7a4',
            0x9164F1: 'mov dword ptr [ecx], edx',
            0x9164F6: 'mov dword ptr [ecx + 4], edx',
            0x9164FC: 'mov dword ptr [ecx + 8], eax',
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B821: 'je 0x91b828',
            0x91B823: 'jmp 0x91e230',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B83B: 'je 0x91e230',
            0x91B84D: 'mov ecx, dword ptr [ebp + 0xc]',
            0x91B852: 'mov dword ptr [ebp - 0x10], edx',
            0x91B9C1: 'push 0x107f53c',
            0x91B9CC: 'call 0xb323e0',
            0x91B9DD: 'mov edx, dword ptr [ebp - 0x10]',
            0x91B9E2: 'cmp edx, dword ptr [ecx]',
            0x91B9F6: 'je 0x91ba08',
            0x91B9FE: 'call 0x926c70',
            0x926C7A: 'cmp dword ptr [eax + 0x1af0], 0',
            0x926C81: 'je 0x926c9b',
            0x926C86: 'call 0x9251f0',
            0x926C8B: 'push 0',
            0x926C90: 'mov ecx, dword ptr [ecx + 0x1ad8]',
            0x926C96: 'call 0x9163b0',
            0x9163B7: 'cmp dword ptr [ebp + 8], 1',
            0x9163BB: 'jne 0x9163de',
            0x9163E1: 'mov dword ptr [eax + 0x770], 0',
            0x9154DF: 'cmp dword ptr [edx + 0x4f8], 2',
            0x9154E6: 'jne 0x91553c',
            0x9154EE: 'mov dword ptr [ecx + 0x770], 3',
            0x915521: 'call eax',
            0x915535: 'call eax',
            0x915542: 'cmp dword ptr [ecx + 0x770], 0',
            0x915551: 'cmp dword ptr [edx + 0x714], 0',
            0x915558: 'je 0x9155bf',
            0x91555A: 'push 0x107ecd0',
            0x915599: 'mov ecx, dword ptr [ecx + 0x714]',
            0x91559F: 'call 0xb3ae20',
            0x9155B6: 'call edx',
        },
    )
    witnesses(
        c,
        {
            702632: 'if ( *(_BYTE *)(this + 6889) == 1 )',
            702634: 'sub_9251F0(this);',
            702635: 'sub_9164A0(*(_DWORD *)(this + 6872));',
            702651: 'if ( *(_DWORD *)(this + 6872) != 0 )',
            702652: 'sub_915B70(*(_BYTE **)(this + 6872), 0);',
            702659: 'if ( *(_BYTE *)(this + 6889) == 2 )',
            702661: 'sub_9251F0(this);',
            702662: 'sub_9164A0(*(_DWORD *)(this + 6872));',
            703826: '*(_DWORD *)(this + 6872) = result;',
            703828: 'heduleGroupBase *)sub_915BB0(*(_DWORD **)(this + 6872), this);',
            695970: '*(this + 453) = a2;',
            696295: '*(_DWORD *)(this + 1904) = 0;',
            696296: '*(float *)(this + 2060) = 0.0;',
            696297: '*(_DWORD *)(this + 1948) = *(_DWORD *)(this + 1812);',
            696298: '*(float *)(this + 1952) = 0.5;',
            696301: '*(_DWORD *)(this + 1956) = *(_DWORD *)(this + 12);',
            696304: '*(_DWORD *)(v2 + 8) = result;',
            704604: 'if ( *(_DWORD *)(this + 6896) != 0 )',
            704606: 'sub_9251F0(this);',
            704607: 'return sub_9163B0(*(_DWORD **)(this + 6872), 0);',
            696248: '*(this + 476) = 0;',
            695551: 'if ( *(_DWORD *)(*((_DWORD *)this + 455) + 1272) == 2 )',
            695553: '*((_DWORD *)this + 476) = 3;',
        },
    )


def report(c, steal_clips, record, check):
    verify(c)
    for g, n, tag in steal_clips:
        if tag != 'M':
            continue
        for moment, flag, linked in product(('J', 'StealIn'), range(2), range(2)):
            w = visual(moment, (g, n), flag, linked)
            record(
                'steal-link',
                moment,
                g,
                n,
                flag,
                linked,
                w.previous,
                w.clear,
                hx(w.link),
                hx(w.reset),
                0 if w.reset else None,
                *((0, 'V+1812', 0.5, 'V+12') if w.archive else (None,) * 4),
            )
    rows = table('號／值', '自己', '對方', 'J+20', '讀 J 改連誰', 'C 當下排', 'C 事件排', 'D 事件改連誰')
    for n, values in KNOWN.items():
        for v in values:
            a = action(n, v)
            other = f'22:{a.other}' if a.other else ''
            flag = flagged(21, v)
            cue = steal_clips[21, a.no, 'M'].event_time('StealIn') is not None
            j, at = actors(a, v, cue)
            now = a.queue
            later = event((21, a.no)).queue if cue else None
            record('steal-diverge', n, v, a.no, a.other, int(cue), now, later, j, at)
            rows.append(
                row(
                    f'{n}／{v}', f'21:{a.no}', other or '—', flag, j or '—', now or '—', later or '—', at or '—'
                )
            )
            for dwell, state in product(range(2), (1, 2)):
                actor = (at if dwell else None) or j or 2
                option = source(state, 0, True)
                record(
                    'steal-visual',
                    n,
                    v,
                    a.no,
                    a.other,
                    flag,
                    j,
                    int(cue and dwell),
                    at if dwell else None,
                    now,
                    later if dwell else None,
                    state,
                    actor,
                    option.source,
                    hx(option.via),
                    option.mode,
                )
    document(
        'view',
        '畫面球連到誰，和邏輯球交給誰，可用不同條件',
        [
            [
                '## 讀 J 看號，通知看旗',
                '',
                '假設 V 在 M+176。`9251F0` 取 V 放 D+6872；有 V 時 `915BB0` 把 **當前 D** 寫 V+1812，與 C+1424、B+1284 都不同。分三次看：',
                '',
                '1. D.v23 讀[歷史](steal-history.md)：組不為 1 又已有 V，先 `916510(1)` 寫 V+2125。組 22 有舊連結還 `915B70(0)` 清 V+2124。只有 **21:1、22:2** 另各呼 `9251F0 → 9164A0`。後者清 V+1904/+2060，把 **新** +1812 備份到 +1948、.5 寫 +1952、V+12 三值存 +1956。',
                '2. D.v25 要 +7008 零且類別相符。`91B9C1` 比 StealIn，`91B9FE → 926C70` **只看 +6896 非零**，重連後 `9163B0(0)` 清 +1904，沒有上面的備份。',
                '3. [V.v23](pick-view.md) 到 `9154DF`，球狀態 2 優先取 **B+1212**，並置 +1904 為 3。否則模式零、有 +1812 才問該 D 的 `BALL`。`steal-visual` 獨立給狀態 1 或 2，起連到 2、模式零，按有無走到 D 事件取樣一次，非連續畫格。',
            ],
            [
                '## 鍵 7 抄鍵 2，M 段、未中不重抽',
                '',
                '表中的「—」只表示這個時點沒有該呼叫，不代表清連結或清佇列。假定[標記](steal-clips.md)各自到達 C 與 D，且各自都未換段；不要求二者同步。',
                *rows,
                '',
                '* 號 1 值 3：7 在 J 就可能連上 V，卻沒有取球；排 2 套用後，V 改看球。號 6 值 1：剛好相反，邏輯已取，[這支](steal-apply.md)的 J 沒連 7，要等 D 的 StealIn。',
                '* 號 3 值 0：J 先連 2，D 的旗又是零。C 若仍是 21:3，卻可以在自己的 StealIn 授給 7。別把[中途換段](steal-notices.md)忽略了。',
            ],
        ],
        check,
    )
