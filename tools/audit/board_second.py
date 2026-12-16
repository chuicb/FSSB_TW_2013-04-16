"""Re-press: notification path, not v85(21). Keep the 511A80 return separate from the 512960 arguments."""

from itertools import product
from typing import NamedTuple

from board_probe import document
from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import census, string
from passing_probe import hx, indexed
from passing_ranges import neighbor
from passing_skills import draw, test_limit
from pick_normal import height
from steal_probe import number
from step_probe import reals

TABLES = {
    'board-window': 'group role phase B1272 B1347 B1338 dtDelta C1848 gapDelta distance P56 limit reached after1848',
    'board-upgrade': 'raw C1228 P56 P72 P332 P731 P732 B1348 input odd cut first last count',
    'board-second': 'C1748 B1338 B1348 P682 P683 raw drawn passed after1500 ret callVA dunk value',
}


def radius(jump):
    return single(2 + single(0.027) * jump)


def allowed(
    timer, distance, jump=50, *, group=16, role=2, phase=1, ball=2, loose=False, tipped=0, disabled=False
):
    """Reached through 4D1DA0. Inputs are the live values when 21 is delivered."""
    return bool(
        not disabled
        and group == 16
        and phase != 4
        and role == 2
        and (not loose or tipped)
        and single(timer) < single(0.2)
        and ball == 2
        and single(distance) < radius(jump)
    )


def limit(h=180, jump=50, rebound=50, extra=0, one=False, two=False, up=False):
    """C1228, not C1224. Flag 6A9C clear."""
    if up:
        return single((single(jump) + single(h) - 199) * single(1.13) + single(extra))
    base = single((single(rebound) + single(h) - 190) * single(0.23) + 20 + single(extra))
    return single(base + (20 if two else 10)) if one else base


class Second(NamedTuple):
    group: int
    ret: int
    site: int | None = None
    dunk: int | None = None
    value: int | None = None


def decide(value, passed, s10, s11, *, up=False, tipped=0):
    if not value:
        return Second(18, 0, 0x511E5D, 0, 0) if s10 else Second(18, 0)
    if tipped == 1:
        return Second(16, 1)
    if up:
        return Second(18, 1, 0x511CAC if passed else 0x511CBE, int(passed), 1)
    if passed and s11:
        return Second(18, 1, 0x511D74, 1, 1)
    if s10:
        return Second(18, 1, 0x511DBE if passed else 0x511E17, 0, 1)
    return Second(16, 1)


def verify(c):
    census(
        c,
        {
            0x4D1DA0: (0x4D723C,),
            0x4C7230: (0x4D1E7C,),
            0x511A80: (0x4C732F,),
            0x512960: (0x511CAC, 0x511CBE, 0x511D74, 0x511DBE, 0x511E17, 0x511E5D, 0x512206, 0x512218),
        },
    )
    require(indexed(c, 0x541B44, 2) == 0x5419DF and string(c, 0x511ACC) == 'TipIn', 'tip input')
    instructions(
        c,
        {
            0x4D1DBB: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4D1DC6: 'jmp 0x4d37a5',
            0x4D1E2D: 'cmp dword ptr [eax + 0x5dc], 0x10',
            0x4D1E42: 'mov eax, dword ptr [edx + 0x80]',
            0x4D1E4E: 'cmp dword ptr [ebp - 0xa8], 4',
            0x4D1E55: 'je 0x4d1e83',
            0x4D1E5D: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x4D1E69: 'cmp dword ptr [ebp - 0xac], 2',
            0x4D1E70: 'je 0x4d1e76',
            0x4C723C: 'cmp dword ptr [eax + 0x5dc], 0x10',
            0x4C7252: 'movzx eax, byte ptr [edx + 0x543]',
            0x4C725B: 'je 0x4c7276',
            0x4C7266: 'movzx eax, byte ptr [edx + 0x53a]',
            0x4C726F: 'jne 0x4c7276',
            0x4C7271: 'jmp 0x4c733f',
            0x4C7279: 'cmp dword ptr [ecx + 0x5a4], 2',
            0x4C7289: 'fld dword ptr [edx + 0x738]',
            0x4C728F: 'fcomp qword ptr [0x107ddb8]',
            0x4C7297: 'test ah, 5',
            0x4C729A: 'jp 0x4c733f',
            0x4C72A9: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x4C72BF: 'fild dword ptr [eax + 0x38]',
            0x4C72C2: 'fmul qword ptr [0x107e9a8]',
            0x4C72C8: 'fadd qword ptr [0x111e350]',
            0x4C72CE: 'fstp dword ptr [ebp - 4]',
            0x4C72D4: 'add ecx, 0x4bc',
            0x4C72F8: 'add eax, 0x164',
            0x4C7315: 'call 0x53a560',
            0x4C731A: 'fstp dword ptr [ebp - 8]',
            0x4C731D: 'fld dword ptr [ebp - 4]',
            0x4C7320: 'fld dword ptr [ebp - 8]',
            0x4C7323: 'fcompp',
            0x4C7325: 'fnstsw ax',
            0x4C7327: 'test ah, 5',
            0x4C732A: 'jp 0x4c733f',
            0x4C7337: 'fldz',
            0x4C7339: 'fstp dword ptr [ecx + 0x738]',
        },
    )
    instructions(
        c,
        {
            0x511AAB: 'mov dword ptr [eax + 0x5dc], 0x12',
            0x511AB5: 'mov dword ptr [ebp - 0x10], 1',
            0x511ABF: 'cmp dword ptr [ecx + 0x6d4], 0',
            0x511AC6: 'je 0x511e31',
            0x511AEF: 'push 1',
            0x511AF1: 'push 0x10',
            0x511AF6: 'call 0x534cf0',
            0x511B12: 'cmp dword ptr [eax + 0x518], 0',
            0x511B2A: 'call 0x5de810',
            0x511B2F: 'fstp dword ptr [ebp - 0x14]',
            0x511B42: 'fadd qword ptr [edx + 0x520]',
            0x511B48: 'fadd dword ptr [ebp - 0x1c]',
            0x511B4B: 'fstp dword ptr [ebp - 0x44]',
            0x511B64: 'call 0x5de030',
            0x511B78: 'call 0x5ded00',
            0x511B80: 'cmp dword ptr [0x11b6aa8], 0',
            0x511B89: 'movzx ecx, byte ptr [ebp - 0x1d]',
            0x511B8F: 'jne 0x511bb9',
            0x511B9A: 'movzx ecx, byte ptr [eax + 0x53b]',
            0x511BA3: 'jne 0x511bb9',
            0x511BAE: 'movzx ecx, byte ptr [eax + 0x544]',
            0x511BB7: 'je 0x511bf8',
            0x511BF0: 'call 0x53ba50',
            0x511BFB: 'add edx, 0x598',
            0x511C01: 'mov eax, dword ptr [ebp - 0x2c]',
            0x511C04: 'mov dword ptr [edx], eax',
            0x511C06: 'mov ecx, dword ptr [ebp - 0x28]',
            0x511C09: 'mov dword ptr [edx + 4], ecx',
            0x511C0C: 'mov eax, dword ptr [ebp - 0x24]',
            0x511C0F: 'mov dword ptr [edx + 8], eax',
            0x511C1B: 'movzx eax, byte ptr [edx + 0x544]',
            0x511C24: 'je 0x511cca',
            0x511C33: 'movzx eax, byte ptr [edx + 0x53a]',
            0x511C3A: 'cmp eax, 1',
            0x511C3D: 'jne 0x511c4e',
            0x511C42: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x511C58: 'fld dword ptr [eax + 0x14c]',
            0x511C6A: 'fild dword ptr [edx + 0x38]',
            0x511C75: 'fld dword ptr [eax + 0x4cc]',
            0x511C7E: 'call 0x511eb0',
            0x511C89: 'push 1',
            0x511C95: 'call 0x4cbf20',
            0x511C9F: 'je 0x511cb3',
            0x511CA1: 'push 1',
            0x511CA7: 'push 1',
            0x511CB3: 'push 1',
            0x511CB9: 'push 0',
            0x511CC3: 'mov al, 1',
        },
    )
    instructions(
        c,
        {
            0x511CD4: 'fld dword ptr [edx + 0x14c]',
            0x511CE1: 'fld dword ptr [eax + 0x4cc]',
            0x511CF3: 'fild dword ptr [edx + 0x48]',
            0x511CFA: 'call 0x511e80',
            0x511D02: 'fstp dword ptr [ebp - 0x18]',
            0x511D05: 'push 3',
            0x511D0A: 'call 0x5417c0',
            0x511D0F: 'fadd dword ptr [ebp - 0x18]',
            0x511D12: 'fstp dword ptr [ebp - 0x18]',
            0x511D15: 'push 1',
            0x511D21: 'call 0x4cbf20',
            0x511D2B: 'je 0x511dd4',
            0x511D3A: 'movzx eax, byte ptr [edx + 0x2ab]',
            0x511D43: 'je 0x511d7b',
            0x511D4E: 'movzx eax, byte ptr [edx + 0x53a]',
            0x511D55: 'cmp eax, 1',
            0x511D58: 'jne 0x511d69',
            0x511D5D: 'mov dword ptr [ecx + 0x5dc], 0x10',
            0x511D69: 'push 1',
            0x511D6F: 'push 1',
            0x511D84: 'movzx edx, byte ptr [ecx + 0x2aa]',
            0x511D8D: 'je 0x511dc5',
            0x511D98: 'movzx edx, byte ptr [ecx + 0x53a]',
            0x511D9F: 'cmp edx, 1',
            0x511DA2: 'jne 0x511db3',
            0x511DA7: 'mov dword ptr [eax + 0x5dc], 0x10',
            0x511DB3: 'push 1',
            0x511DB9: 'push 0',
            0x511DC8: 'mov dword ptr [edx + 0x5dc], 0x10',
            0x511DDD: 'movzx edx, byte ptr [ecx + 0x2aa]',
            0x511DE6: 'je 0x511e1e',
            0x511DF1: 'movzx edx, byte ptr [ecx + 0x53a]',
            0x511DF8: 'cmp edx, 1',
            0x511DFB: 'jne 0x511e0c',
            0x511E00: 'mov dword ptr [eax + 0x5dc], 0x10',
            0x511E0C: 'push 1',
            0x511E12: 'push 0',
            0x511E21: 'mov dword ptr [edx + 0x5dc], 0x10',
            0x511E2B: 'mov al, 1',
            0x511E3A: 'movzx edx, byte ptr [ecx + 0x2aa]',
            0x511E43: 'je 0x511e62',
            0x511E48: 'mov dword ptr [eax + 0x6d4], 0',
            0x511E52: 'push 0',
            0x511E58: 'push 0',
            0x511E62: 'xor al, al',
        },
    )
    instructions(
        c,
        {
            0x511E84: 'fld dword ptr [ebp + 8]',
            0x511E87: 'fadd dword ptr [ebp + 0xc]',
            0x511E8A: 'fsub qword ptr [0x107e990]',
            0x511E90: 'fmul qword ptr [0x107f438]',
            0x511E96: 'fadd qword ptr [0x107e488]',
            0x511E9C: 'fadd dword ptr [ebp + 0x10]',
            0x511E9F: 'fstp dword ptr [ebp - 4]',
            0x511EA2: 'fld dword ptr [ebp - 4]',
            0x511EB4: 'fld dword ptr [ebp + 8]',
            0x511EB7: 'fadd dword ptr [ebp + 0xc]',
            0x511EBA: 'fsub qword ptr [0x107f448]',
            0x511EC0: 'fmul qword ptr [0x107f440]',
            0x511EC6: 'fadd dword ptr [ebp + 0x10]',
            0x511EC9: 'fstp dword ptr [ebp - 4]',
            0x511ECC: 'fld dword ptr [ebp - 4]',
            0x5417D3: 'fldz',
            0x5417D5: 'fstp dword ptr [ebp - 4]',
            0x5417E1: 'sub ecx, 1',
            0x5417E7: 'cmp dword ptr [ebp - 0x1c], 3',
            0x5417F4: 'jmp dword ptr [edx*4 + 0x541b44]',
            0x5419DF: 'cmp dword ptr [0x11b6a9c], 0',
            0x5419E6: 'je 0x541a7c',
            0x541A85: 'movzx edx, byte ptr [ecx + 0x2db]',
            0x541A8E: 'je 0x541ab6',
            0x541A90: 'fld dword ptr [0x107cf14]',
            0x541AA2: 'movzx edx, byte ptr [ecx + 0x2dc]',
            0x541AAB: 'je 0x541ab6',
            0x541AAD: 'fld dword ptr [0x107e480]',
            0x4CBF29: 'call 0xb33c60',
            0x4CBF4B: 'mov byte ptr [ebp - 1], 1',
            0x4CBF62: 'cmp dword ptr [ebp + 0xc], 0',
            0x4CBF68: 'call 0x49d800',
            0x4CBF9C: 'fsubr qword ptr [0x107ddb0]',
            0x4CBFA2: 'fstp dword ptr [ebp + 8]',
        },
    )
    reals(
        c,
        {
            0x4C728F: single(0.2),
            0x4C72C2: single(0.027),
            0x4C72C8: 2,
            0x511E8A: 190,
            0x511E90: single(0.23),
            0x511E96: 20,
            0x511EBA: 199,
            0x511EC0: single(1.13),
            0x541A90: 10,
            0x541AAD: 20,
        },
    )
    witnesses(
        c,
        {
            200014: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1256) + 836) != 0 )',
            200023: 'if ( *(_DWORD *)(this + 1500) == 16 )',
            200025: '*)(this + 1484) + 128) != 4 && *(_DWORD *)(this + 1444) == 2 )',
            195238: '1347) == 0 || *(_BYTE *)(*(_DWORD *)(this + 1488) + 1338) != 0)',
            195240: '&& *(float *)(this + 1848) < 0.20000000298023224',
            195243: ')(*(_DWORD *)(this + 1256) + 56) * 0.027000000700354576 + 2.0;',
            195254: '*(float *)(this + 1848) = 0.0;',
            226460: '*(_DWORD *)(a1 + 1500) = 18;',
            226462: 'if ( *(_DWORD *)(a1 + 1748) == 0 )',
            226464: 'if ( *(_BYTE *)(*(_DWORD *)(a1 + 1256) + 682) != 0 )',
            226467: 'sub_512960(a1, result, 0, v18, 0);',
            226473: 'result = sub_534CF0((int *)a1, 16, 1u, *v7);',
            226481: 'v6 = v17 + *(double *)(*(_DWORD *)(a1 + 1488) + 1312) + v15;',
            226487: '1339) != 0 || *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1348) != 0) )',
            226498: '*(_DWORD *)(a1 + 1432) = v11;',
            226503: 'if ( *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1338) == 1 )',
            226509: 'sub_511EB0(*(float *)(a1 + 1228), v5, *(float *)(*(_DWORD *)(a1 + 1256) + 332));',
            226517: 'sub_511E80(v4, *(float *)(a1 + 1228), *(float *)(*(_DWORD *)(a1 + 1256) + 332));',
            226522: 'if ( sub_4CBF20(v16, 1) == 0 )',
            226524: 'if ( *(_BYTE *)(*(_DWORD *)(a1 + 1256) + 682) == 0 )',
            226535: 'sub_512960(a1, result, 0, v18, 1);',
            226538: 'if ( *(_BYTE *)(*(_DWORD *)(a1 + 1256) + 683) == 0 )',
            226555: 'sub_512960(a1, result, 1, v18, 1);',
            226559: 'return result;',
            248132: '", &Comp, ReturnedString, 0xAu, ".\\\\FameSkillTest.ini") != 0 )',
            248135: '", &Comp, ReturnedString, 0xAu, ".\\\\FameSkillTest.ini") != 0 )',
            248141: 'else if ( *(_BYTE *)(*(this + 314) + 731) != 0 )',
            248144: 'if ( *(_BYTE *)(*(this + 314) + 732) != 0 )',
        },
    )


def report(c, record, check):
    verify(c)
    for g, r, k, b, l, t, i, j in product(
        (16, 18), (2, 3), (1, 4), (1, 2), range(2), range(3), (-1, 0, 1), (-1, 0, 1)
    ):
        tm, d = neighbor(0.2, i), neighbor(radius(50), j)
        ok = allowed(tm, d, group=g, role=r, phase=k, ball=b, loose=l, tipped=t)
        record(
            'board-window',
            g,
            r,
            k,
            b,
            l,
            t,
            i,
            number(tm),
            j,
            number(d),
            50,
            number(radius(50)),
            int(ok),
            number(0 if ok else tm),
        )
    rows = table('B+1348', 'P+731 / 732', '交值約', '偶：過的 r', '奇：過的 r')
    draws = [draw(i) for i in range(32768)]
    cache = {}
    for (raw, j, r, x), one, two, up in product(
        ((180, 50, 50, 0), (209, 60, 40, 2), (159, 20, 70, -1), (180, 20, 30, -26)),
        range(2),
        range(2),
        range(2),
    ):
        h = height(raw)[1]
        p = limit(h, j, r, x, one, two, up)
        spans = []
        for odd in range(2):
            if (p, odd) not in cache:
                ok = [i for i, v in enumerate(draws) if test_limit(p, odd, v)[1]]
                cache[p, odd] = (ok[0], ok[-1], len(ok)) if ok else (None, None, 0)
            lo, hi, n = cache[p, odd]
            spans.append(f'{lo}…{hi}' if n else '—')
            record(
                'board-upgrade',
                raw,
                number(h),
                j,
                r,
                x,
                one,
                two,
                up,
                number(p),
                odd,
                number(test_limit(p, odd, 0)[0]),
                lo,
                hi,
                n,
            )
        if raw == 180 and x == 0 and (not up or one == two == 0):
            rows.append(row(up, f'{one} / {two}', number(p), *spans))
    cases = table('原值', 'S10 / S11', '偶，r=0', '偶，r=32767')
    for value, t, up, s10, s11 in product(range(2), range(3), range(2), range(2), range(2)):
        labels = []
        for i in (0, 32767):
            asked = bool(value and not (up and t == 1))
            p = asked and test_limit(limit(up=up), 0, draw(i))[1]
            a = decide(value, p, s10, s11, up=up, tipped=t)
            record(
                'board-second',
                value,
                t,
                up,
                s10,
                s11,
                i,
                int(asked),
                int(p) if asked else '',
                a.group,
                a.ret,
                hx(a.site),
                a.dunk,
                a.value,
            )
            labels.append(f'{a.group}／' + (f'{a.dunk}、{a.value}' if a.site else '不呼'))
        if t == up == 0:
            cases.append(row(value, f'{s10} / {s11}', *labels))
    document(
        'second',
        '第二下 D：有 21，還要趕在授球之前',
        [
            [
                '## 兩個 .2 不同',
                '',
                '在[鍵窗](board-input.md)內收到 21，`4D723C → 4D1DA0`。這裡看 P+836 零，當前是 **16**、L+128 不等於 4、角色 **2**，交 `4C7230`。原來是火鍋 19 的另一支不在此例。沒問 20、+1678 或 &2。',
                '* 重驗組、角色；B+1347 零或 +1338 非零，**C+1848 < .2f**，球 **2**。這個秒是[更新 16](board-touch.md)加的，恰 .2 不過；U+120 恰 .2 仍可分到 21。',
                '* `4C72BF` 存 `f(2+.027f×P[+56])`，J=50 約 3.35。`4C7315` 存此刻 **L+356 到 C+1212** 的水平距離。`4C7320` 距在 st0，嚴格小於才 `4C732F → 511A80`，回來就清 +1848，**不問 al**。`board-window` 以相鄰 float 跨兩界。',
                '若是 2 從 (−9.25,0,0) 提案、[回覆](board-relay.md)已把框改正，這時距 19.75，過不了。改給 7 勝，在 (−9.75,0,0) 對負框只距 .75，卻是**角色 3**，在問距離之前就退。不能把回 1 當作已經改角色，也不能拿剛才 2 對負框的 1.25。',
            ],
            [
                '## 先改 18，才看有沒有 +1748',
                '',
                '非零且有舊解，`511AF6` 再查 **16:1** 的 `TipIn`，`511B64` 重算[外推點](board-predict.md)到 C+1432。這裡不因 +1339 改拿現點。方向預設 1；6AA8 開且解旗、B+1339、B+1348 至少一個非零，才 `511BF0` 另求[方向](board-direction.md)。沒解時不補一個三元組。',
                '設 h=[C+1228](pick-normal.md)，a=P+332，6A9C 關。兩式各走 [4CBF20(…,1)](passing-skills.md)；先取 r，值 ≤0 不過，正值才補到至少 4.9f。抽到的不是命中與否。',
                '* B+1348 零：`511E80` 是 `f((P[+72]+h−190)×.23f+20+a)`，再存一次加上 `5417C0(3)` 的結果。+731 關給 0，開給 10、再開 +732 改給 20。不是加到 30。6A9C 開另有 `TIPDUNK_UPGRADE1/2` 的字串讀取，不套常量。',
                '* B+1348 非零，+1338 恰 1 先退回 16，否則 `511EB0` 是 `f((h+P[+56]−199)×1.13f+a)`，不加上項，通過交灌、失敗交補，**不再查 S10/S11**。',
                '取 h=180、兩能力 50、a=0。奇偶是 GetTickCount，不是 r。',
                *rows,
            ],
            [
                '## 會不會送出，不能看返回值',
                '',
                '下表 B+1348、+1338、+731 和 +732 都為零；[技能](skill-flags.md) S10、S11 在 P+682、+683。每格是「結束組／交 `512960` 的灌旗、末參」。',
                *cases,
                '',
                '* 原 +1748=0 不比較，S10 才走 `511E5D`。**都留 18、回 0**。於是可能既沒呼、也沒自動回 16；若 [1011](board-apply.md) 此刻才交，會碰到跳過條件。',
                '* 非零 **都回 1**。一般支先比較，過且 S11 走灌；否則要 S10 才補。沒有資格或 +1338 **恰 1** 就改回 16。`board-second` 另給 2 作非零而非 1 的對照。`511EE0` 還有兩處呼入，不接成這一次 21。接查[選號與第二次比較](board-finish.md)。',
            ],
        ],
        check,
    )
