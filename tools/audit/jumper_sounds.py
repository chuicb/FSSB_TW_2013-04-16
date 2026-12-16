"""914780: sound-map calls and rim names use different tests. No audio or animation playback."""

from collections import Counter
from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_edges import BOARD, DUNK, GOAL, RIM, edge, sweep
from jumper_probe import document
from opening_probe import census, string
from passing_probe import hx
from passing_ranges import neighbor
from steal_probe import number
from step_probe import reals

TABLES = {
    'jumper-sounds': 'event speed key callVA path format hz channels bits dataBytes flatCount mirrorCount',
    'jumper-sign': 'event oldX norm roll key callVA Moffset literal requestVA',
    'jumper-cues': 'sector list index tick count names keys calls rngCalls',
}
SOUND = {
    0: (BOARD, '>8', 0x91503C),
    1: (BOARD, '≤8', 0x915068),
    14: (GOAL, '任', 0x9150E4),
    17: (RIM, '>8', 0x914F6E),
    18: (RIM, '≤8', 0x914F9A),
}
# Positive X first. Columns: literal VA, 9283C0 call VA.
NAMES = {
    'FAILED': ((0x914E70, 0x914EC9), (0x914ED4, 0x914F2B)),
    'S_FRONT': ((0x91511D, 0x915174), (0x91517F, 0x9151D6)),
    'S_LEFT': ((0x915204, 0x91525B), (0x915266, 0x9152BD)),
    'S_RIGHT': ((0x9152EB, 0x915342), (0x91534D, 0x9153A4)),
    'S_BACK': ((0x9153D2, 0x915429), (0x915434, 0x91548B)),
}


def key(name, norm):
    if name == GOAL:
        return 14
    if name in (RIM, BOARD):
        return (17 if name == RIM else 0) + int(single(norm) <= 8)
    return None


class Cue(NamedTuple):
    key: int | None
    offset: int | None = None
    motion: str = ''
    request: int | None = None


def cue(name, norm, x, roll=None):
    k = key(name, norm)
    if name not in (GOAL, RIM):
        return Cue(k)
    if name == GOAL:
        require(roll in range(4), 'supply the residue mod 4')
        suffix = ('S_FRONT', 'S_LEFT', 'S_RIGHT', 'S_BACK')[roll]
    else:
        suffix = 'FAILED'
    alt = single(x) <= 0
    return Cue(k, 184 if alt else 180, 'R_S_SHOT_' + suffix, NAMES[suffix][alt][1])


def verify(c):
    census(
        c,
        {
            0x9283C0: (
                *(call for sites in NAMES.values() for _, call in sites),
                0x91C0C7,
                0x91C129,
                0x91C1AE,
                0x91C210,
                0x91C2DF,
                0x91C341,
            )
        },
    )
    for suffix, sites in NAMES.items():
        require(all(string(c, p) == 'R_S_SHOT_' + suffix for p, _ in sites), 'rim names')
        for i, (_, call) in enumerate(sites):
            instructions(c, {call - 7: 'call 0x5816a0' if i else 'call 0x581680'})
    require([string(c, p) for p in (0x914E34, 0x914FCB, 0x915099)] == [RIM, BOARD, GOAL], 'V names')
    instructions(
        c,
        {
            0x914E40: 'call 0xb32bc0',
            0x914E54: 'je 0x914fa4',
            0x914E60: 'fld dword ptr [edx + 0xc]',
            0x914E63: 'fcomp qword ptr [0x111e340]',
            0x914E6B: 'test ah, 0x41',
            0x914E6E: 'jne 0x914ed4',
            0x914E7B: 'call 0xb323e0',
            0x914EBB: 'mov eax, dword ptr [edx + 0x30]',
            0x914F37: 'call 0x487d10',
            0x914F3C: 'fcomp qword ptr [0x107ab28]',
            0x914F44: 'test ah, 0x41',
            0x914F47: 'jne 0x914f75',
            0x914F49: 'push 0',
            0x914F4B: 'push 0x11',
            0x914F6E: 'call 0x55f230',
            0x914F75: 'push 0',
            0x914F77: 'push 0x12',
            0x914F9A: 'call 0x55f230',
            0x914FD7: 'call 0xb32bc0',
            0x914FEB: 'je 0x915072',
            0x915003: 'call 0x487d10',
            0x915008: 'fcomp qword ptr [0x107ab28]',
            0x915010: 'test ah, 0x41',
            0x915013: 'jne 0x915043',
            0x915015: 'push 0',
            0x915017: 'push 0',
            0x91503C: 'call 0x55f230',
            0x915043: 'push 0',
            0x915045: 'push 1',
            0x915068: 'call 0x55f230',
            0x9150A5: 'call 0xb32bc0',
            0x9150B9: 'je 0x915494',
            0x9150BF: 'push 0',
            0x9150C1: 'push 0xe',
            0x9150E4: 'call 0x55f230',
            0x9150E9: 'call 0xaeaa00',
            0x9150EE: 'and eax, 0x80000003',
            0x9150FD: 'cmp dword ptr [ebp - 0x7c], 0',
            0x915101: 'jne 0x9151e4',
            0x91510D: 'fld dword ptr [ecx + 0xc]',
            0x915110: 'fcomp qword ptr [0x111e340]',
            0x91511B: 'jne 0x91517f',
            0x9151E4: 'cmp dword ptr [ebp - 0x7c], 1',
            0x9151E8: 'jne 0x9152cb',
            0x9151F4: 'fld dword ptr [ecx + 0xc]',
            0x9151F7: 'fcomp qword ptr [0x111e340]',
            0x915202: 'jne 0x915266',
            0x9152CB: 'cmp dword ptr [ebp - 0x7c], 2',
            0x9152CF: 'jne 0x9153b2',
            0x9152DB: 'fld dword ptr [ecx + 0xc]',
            0x9152DE: 'fcomp qword ptr [0x111e340]',
            0x9152E9: 'jne 0x91534d',
            0x9153B2: 'cmp dword ptr [ebp - 0x7c], 3',
            0x9153B6: 'jne 0x915494',
            0x9153C2: 'fld dword ptr [ecx + 0xc]',
            0x9153C5: 'fcomp qword ptr [0x111e340]',
            0x9153D0: 'jne 0x915434',
            0x58168A: 'mov eax, dword ptr [eax + 0xb4]',
            0x5816AA: 'mov eax, dword ptr [eax + 0xb8]',
            0x928402: 'fld1',
            0x928407: 'mov eax, dword ptr [ebp + 8]',
            0x92840A: 'push eax',
            0x92840E: 'mov edx, dword ptr [ecx + 0x728]',
            0x928414: 'push edx',
            0x928415: 'push 0',
            0x92841F: 'mov eax, dword ptr [edx + 0x2c]',
            0x928422: 'call eax',
        },
    )
    reals(c, {0x914E63: 0, 0x914F3C: 8, 0x915008: 8, 0x915110: 0, 0x9151F7: 0, 0x9152DE: 0, 0x9153C5: 0})
    witnesses(
        c,
        {
            695683: 'v4 = sub_B32BC0(*(char **)v127, "CollRim");',
            695690: 'v10 = sub_B32BC0(*(char **)v127, "CollBoard");',
            695697: 'v13 = sub_B32BC0(*(char **)v127, "GoalIn");',
            695703: 'sub_55F230(v14, 14, 0);',
            695704: 'v124 = sub_AEAA00() % 4;',
            695710: 'v38 = sub_B323E0(&v109, "R_S_SHOT_S_FRONT");',
            695733: 'v36 = sub_B323E0(&v107, "R_S_SHOT_S_LEFT");',
            695754: 'LOBYTE(v143) = 11;',
            695782: 'v33 = sub_B323E0(&v104, "R_S_SHOT_S_BACK");',
            695795: 'else if ( sub_487D10((float *)v126) <= 8.0 )',
            695798: 'sub_55F230(v12, 1, 0);',
            695803: 'sub_55F230(v11, 0, 0);',
            695810: 'v40 = sub_B323E0(&v111, "R_S_SHOT_FAILED");',
            695824: 'sub_9283C0(v6, X_4);',
            695826: 'if ( sub_487D10((float *)v126) <= 8.0 )',
            695829: 'sub_55F230(v9, 18, 0);',
            695834: 'sub_55F230(v8, 17, 0);',
            705417: 'return (*(int (__cdecl **)(_DWORD))(*(_DWORD *)this + 44))(0);',
        },
    )


def report(c, sc, pool, pick_handles, record, check):
    verify(c)
    for atom, x, n in product((BOARD, RIM, GOAL, *DUNK, ''), (-1, 0, 1), (neighbor(8, -1), 8, neighbor(8, 1))):
        for r in range(4) if atom == GOAL else (None,):
            result = cue(atom, n, x, r)
            k = result.key
            record(
                'jumper-sign',
                atom,
                x,
                number(n),
                r,
                k,
                hx(SOUND[k][2]) if k is not None else '',
                result.offset,
                result.motion,
                hx(result.request),
            )
    counts = (Counter(), Counter())
    for sector, items in pool.items():
        for q in items:
            for tick, _, _, w in sweep(q, 0.125):
                for mirror in range(2):
                    edges = [edge(sector, q, i, mirror) for i in w]
                    keys = [k for e in edges if (k := key(e.name, e.norm)) is not None]
                    counts[mirror].update(keys)
                    if not mirror:
                        names = [e.name or '未寫' for e in edges]
                        record(
                            'jumper-cues',
                            sector,
                            q.tag,
                            q.index,
                            tick,
                            len(w),
                            csv(names),
                            csv(keys),
                            csv(hx(SOUND[k][2]) for k in keys),
                            names.count(GOAL),
                        )
    rows = table('字串', 'ΔV 長', '鍵', '呼叫', '路徑', '資料 B', '原側', '反側')
    for k, (atom, test, pc) in SOUND.items():
        path = pick_handles[k]
        meta = sc.audio_files[path]
        a, b = (t[k] for t in counts)
        record(
            'jumper-sounds',
            atom,
            test,
            k,
            hx(pc),
            path,
            meta.container,
            meta.hz,
            meta.channels,
            meta.bits,
            meta.data_bytes,
            a,
            b,
        )
        rows.append(row(atom, test, k, hx(pc), path, meta.data_bytes, a, b))
    document(
        'sounds',
        '碰框也能進球，FAILED 不是投失判決',
        [
            [
                '## `914780` 只比三個名字',
                '',
                '沿[取段窗](jumper-edges.md)的 .125 例，**每解跑一遍**。末兩欄數 `55F230(鍵,0)` 的候選呼叫。ΔV 跟解的末速度有關，方向改變時可換鍵；不是拿球高選。`jumper-sounds` 連到[同一批固定鍵](pick-render.md)的實檔。仍有[聲音開關](pick-ground.md)，未執行播放。',
                *rows,
                '',
                '* `DunkGoalIn`、`DunkNoGoal`、未寫（這批是單段 air）都不命中三次比較。`CollBoard` 可以給 **0**，不是空白；它不走下面兩支 `9283C0`。',
                '* `jumper-cues` 合併單窗，不反 X，事件順序不變。28 success 1 第 14 次可連問板、框、網三個鍵；即使中途見 FAILED 仍有 GoalIn。',
            ],
            [
                '## 哪個籃框，哪個字面鍵？',
                '',
                '1. `CollRim` 先取 `R_S_SHOT_FAILED`，`GoalIn` 先給聲音 14，再看 `9150E9` 的一次 `AEAA00()%4`，0…3 各給 `R_S_SHOT_S_FRONT / LEFT / RIGHT / BACK`（同前綴）。是另一次抽值，不是 [540830](jumper-pool.md) 或 [4C8F20](jumper-draw.md)。',
                '2. `jumper-sign` 的 oldX 是當下 V+12，**還沒**到這輪 `9154DF` 以下換位。嚴格正用 `581680` 取 M+180，含零的另側用 `5816A0` 取 M+184；同一窗這裡未見按段末 x 改側。表設各次讀值穩定。',
                '3. C L705417 看似只交 0；PE `928407…928422` 確實另壓傳入值與 +1832，呼 v11。五個名稱另可對[場地包的 rim.sap](stage-models.md)。這些都不是把分加到 [H+208/212](jumper-score.md) 的位置。',
            ],
        ],
        check,
    )
