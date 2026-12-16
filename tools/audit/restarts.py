"""Cross-check selected peer handlers and the distinct possession/restart branches."""

from collections import defaultdict

import loose_ball
import peer
from client import instructions, publish, require, row, single, table
from clocks import PHASE, number
from dispatch import walk
from periods import refs
from wire import integer, push_args

TABLES = {
    **loose_ball.TABLES,
    'match-routes': 'id direction writer makeLine makePC handoff layer selectorPC slot reader readLine writeTrace readTrace',
}
# These are the IDs in the reviewed slices, *not* an assertion that an encounter needs all of them.
IDS = {
    1013,
    1245,
    6500,
    *range(6600, 6613),
    6614,
    6615,
    6618,
    6619,
    6625,
    *range(6627, 6632),
    6640,
    6660,
    6661,
    6702,
    6703,
}


def targets(c, rx):
    """Keep indirect targets tied to the *receiving* layer, and require a cursor argument."""
    out = defaultdict(list)
    for dispatcher, layer in peer.LAYERS.items():
        calls, _ = walk(c, dispatcher)
        for n, name, reader, shape in rx:
            if n not in IDS or name != layer:
                continue
            matches = []
            for (pc, target, arg), mask in calls.items():
                if not arg or not (mask >> n) & 1:
                    continue
                slot = ''
                if isinstance(target, str) and target.startswith('v'):
                    slot = target
                    target = c.u32(c.vt['CLogicLayer_' + layer] + 4 * int(slot[1:]))
                if target == reader:
                    matches.append((pc, slot))
            ((pc, slot),) = matches
            out[n, layer == 'Host'].append((layer, pc, slot, reader, shape))
    return out


def routes(c, rx, tx, record):
    endpoints = targets(c, rx)
    seen = set()
    traces = defaultdict(set)
    count = 0
    for n, fn, line, sink, shape in tx:
        if n not in IDS:
            continue
        require(sink in ('→H', '→C', '→C 同號'), f'{n} handoff')
        to_host = sink == '→H'
        code = c.asm(fn)
        (i,) = [j for j, (_, op, t) in enumerate(code) if (op, t) == ('call', hex(peer.CREATE))]
        made = integer(push_args(code, i, 1)[0])
        if made is None:
            require(fn == 0xA56980 and n == 1013 and sink == '→C 同號', 'forwarded 1013')
        else:
            require(made == n, f'peer constructor {fn:X}')
        (handoff,) = [
            v for v, op, t in code[i + 1 :] if op == 'call' and t == ('0xa1a8d0' if to_host else '0xa57890')
        ]
        for layer, pc, slot, reader, other in endpoints[n, to_host]:
            seen.add((n, to_host))
            traces[n].update((shape, other))
            record(
                'match-routes',
                n,
                sink,
                f'{fn:X}',
                line,
                f'{code[i][0]:X}',
                f'{handoff:X}',
                layer,
                f'{pc:X}',
                slot,
                f'{reader:X}',
                c.line[reader],
                shape,
                other,
            )
            count += 1
    require(seen == endpoints.keys() and traces.keys() == IDS, 'match peer coverage')
    require(
        traces[6500] == {'d,i,f×7'}
        and traces[1013] == {'6A68〔b×4,f,f / b×4,w,w〕'}
        and traces[6619] == {'—', 'd'},
        'pickup and relay shapes',
    )
    return count


def inside(bx, bz, x, z):
    """A15670: four stored floats, constants in double precision. Not a closed rectangle."""
    bx, bz, x, z = map(single, (bx, bz, x, z))
    return bz - 2 < z < bz + 2 and (x > bx - 4.25 if bx >= 0 else x < bx + 4.25)


def zone(classes, ball, marked):
    """Category list already filtered by A15670. No conversion from team or player names."""
    others = classes.count(2)
    amount = int(1 in classes) + (others if ball == 4 else min(2, others))
    entered = amount >= 3
    return amount, (None if entered == marked else 6627 if entered else 6628)


def violations(c):
    instructions(
        c,
        {
            0xA1741D: 'add ecx, 0x710',
            0xA17494: 'add ecx, 0x164',
            0xA1567F: 'add ecx, 0x4bc',
            0xA15699: 'fld dword ptr [edx + 0x164]',
            0xA156AF: 'fld dword ptr [eax + 0x16c]',
            0xA156B5: 'fadd qword ptr [0x111e350]',
            0xA156C5: 'jp 0xa15701',
            0xA156D0: 'fsub qword ptr [0x111e350]',
            0xA156E0: 'jne 0xa15701',
            0xA156EB: 'fadd qword ptr [0x107e608]',
            0xA156FB: 'jp 0xa15701',
            0xA1570C: 'fadd qword ptr [0x111e350]',
            0xA1571C: 'jp 0xa15758',
            0xA15727: 'fsub qword ptr [0x111e350]',
            0xA15737: 'jne 0xa15758',
            0xA15742: 'fsub qword ptr [0x107e608]',
            0xA15752: 'jne 0xa15758',
            0xA15946: 'cmp dword ptr [0x11b6804], 1',
            0xA15964: 'cmp dword ptr [ecx + 0x1f8], 1',
            0xA15983: 'movzx ecx, byte ptr [eax + 0x36f]',
            0xA1599E: 'movzx ecx, byte ptr [eax + 0x53e]',
            0xA15A45: 'mov edx, dword ptr [ecx + 0x5a4]',
            0xA15A67: 'call 0xa15670',
            0xA15AC3: 'mov eax, dword ptr [edx + 0x5a4]',
            0xA15AE5: 'call 0xa15670',
            0xA15AF1: 'cmp dword ptr [ebp - 0x405c], 2',
            0xA15B17: 'call 0x4812b0',
            0xA15B1C: 'cmp eax, 4',
            0xA15B47: 'cmp dword ptr [ebp - 0x405c], 3',
            0xA15B67: 'mov byte ptr [eax + 0x4c8], 1',
            0xA15B74: 'call 0xa15550',
            0xA15BA8: 'mov byte ptr [eax + 0x4c8], 0',
            0xA15BB5: 'call 0xa155e0',
            0xA4CAAA: 'mov byte ptr [eax + 0xac], 1',
            0xA4CAB4: 'mov dword ptr [ecx + 0xb0], 3',
            0xA4CB0B: 'mov byte ptr [eax + 0xac], 0',
            0xA4CB18: 'mov dword ptr [ecx + 0xb0], 3',
            0xA4AA55: 'movzx eax, byte ptr [edx + 0x656]',
            0xA4AAB2: 'call 0xa47880',
            0xA4AADE: 'fcomp qword ptr [0x111e330]',
            0xA4AAE9: 'jne 0xa4ab4a',
            0xA4AB1D: 'mov dword ptr [edx + 0xb0], ecx',
            0xA4AB36: 'call 0xa47880',
            0xA4AB5D: 'push 0',
            0xA4AB65: 'call 0xa47880',
            0xA4AC2C: 'mov dword ptr [0x11b6084], 0xf',
            0xA4AC3C: 'call 0xa47b80',
            0xA4ACA1: 'call 0xc6f3e0',
            0xA4AE8F: 'call 0xa479d0',
            0xA4AEB1: 'movzx eax, byte ptr [0x11b6083]',
            0xA4AED5: 'fcomp qword ptr [0x107ab28]',
            0xA4AEE0: 'jne 0xa4b03a',
            0xA4AF29: 'cmp dword ptr [eax + 0x20], 0',
            0xA4AF38: 'fld dword ptr [edx + 0x4bc]',
            0xA4AF49: 'jnp 0xa4af7b',
            0xA4AF64: 'fld dword ptr [edx + 0x4bc]',
            0xA4AF75: 'jne 0xa4b03a',
            0xA4AF81: 'call 0xa47a60',
            0xA4AFB1: 'mov dword ptr [0x11b6084], 9',
            0xA4B01B: 'call 0x580ba0',
            0xA1774D: 'mov dword ptr [0x11b604c], 2',
            0xA17774: 'call 0xa37d60',
            0xA177C8: 'call 0xa37d60',
            0xA17810: 'call 0xa37d60',
            0x486F4C: 'cmp dword ptr [eax + 0x5a4], 1',
            0x486F62: 'cmp dword ptr [edx + 0x80], 1',
            0x486F94: 'call 0x5813c0',
            0x486FCB: 'cmp dword ptr [eax + 0x690], 5',
            0x48700F: 'mov dword ptr [0x11b604c], 3',
            0x487022: 'call 0xa37cd0',
            0x487052: 'call 0xa37cd0',
            0x487059: 'cmp dword ptr [0x11b604c], 3',
            0x487087: 'mov dword ptr [0x11b604c], 0',
            0x48709A: 'call 0xa37c40',
            0x4870CA: 'call 0xa37c40',
            0xA485D9: 'cmp dword ptr [0x11b6084], 8',
            0xA485E5: 'call 0xa47c10',
            0xA4860C: 'mov dword ptr [0x11b6084], 8',
            0xA48616: 'mov dword ptr [0x1188620], 0x14',
        },
    )
    require(
        [number(c, v) for v in (0x111E350, 0x107E608, 0x111E330, 0x107AB28)] == [2, 4.25, 1, 8], 'zone bounds'
    )
    require(' + 318)' in c.lines[163981] and '4.25' in c.lines[818085] and '4.25' in c.lines[818088], 'zone C')
    refs(c, {0xA37C40: [0x48709A, 0x4870CA], 0xA47AF0: []})
    lines = table('區內角色 +1444', '球狀態', '原 L+1224', '合計', '這輪建構')
    for cs, b, marked in (
        ((1, 1, 2), 1, 0),
        ((1, 2, 2), 1, 0),
        ((1, 2, 2), 1, 1),
        ((2, 2, 2), 1, 1),
        ((2, 2, 2), 4, 0),
        ((1, 2, 3), 4, 1),
    ):
        amount, emit = zone(cs, b, marked)
        lines.append(row(','.join(map(str, cs)), b, marked, amount, emit or '—'))
    return lines


def reasons(c):
    refs(
        c,
        {
            0xA46110: [0xA4A2E9, 0xA4A6E4, 0xA4B2E1, 0xA4B3D6],
            0xA468A0: [0xA4A2F8, 0xA4A58A, 0xA4A5EF, 0xA4A6F3, 0xA4B5A2],
        },
    )
    instructions(
        c,
        {
            0xA49F20: 'mov dword ptr [0x11b6084], 4',
            0xA4A110: 'mov dword ptr [0x11b6084], 1',
            0xA4A160: 'call 0xa47220',
            0xA4A298: 'mov dword ptr [0x11b6084], 2',
            0xA4A2DC: 'mov eax, dword ptr [ebp - 0x4110]',
            0xA4A2E2: 'push eax',
            0xA4A2F0: 'push 7',
            0xA4A56F: 'cmp dword ptr [ebp - 0x81e4], 0',
            0xA4A582: 'push 6',
            0xA4A5C2: 'cmp dword ptr [ebp - 0x81ec], 1',
            0xA4A5D1: 'fld dword ptr [0x107a908]',
            0xA4A5E7: 'push 6',
            0xA4616B: 'call 0xa58ff0',
            0xA468DB: 'call 0xa58ff0',
            0xA472B0: 'call 0xa58ff0',
            0xA328DE: 'mov dword ptr [eax + 0x390], ecx',
            0xA34655: 'mov dword ptr [ecx + 0x390], edx',
        },
    )
    lines = table('Host 階段', '判讀依據（Game 分支）', 'M=2 的 6600 首欄', '其餘 6601 首欄')
    for (phase, pc, n), label, line in (
        ((7, 0xA4A1FA, 7), '6606 → call_violation', 831634),
        ((8, 0xA4A1C4, 12), '6618 → call_violation_backcourt', 831812),
        ((9, 0xA4A1D9, 10), '6614 → call_violation_8sec', 831754),
        ((10, 0xA4A1EE, 9), '6615 → call_violation_5sec', 831694),
        ((15, 0xA4A1FA, 7), '6630 → call_violation_3sec', 831873),
    ):
        instructions(c, {pc: f'mov dword ptr [ebp - 0x4110], {n if n < 10 else hex(n)}'})
        require(f'"{label.split()[-1]}"' in c.lines[line], 'violation text')
        lines.append(row(phase, f'{label}（L{line}）', n, 7))
    require(
        [
            integer(s.split(', ')[1])
            for pc, op, s in c.asm(0xA48EB0)
            if 0xA4A18A <= pc <= 0xA4A1AE and op == 'cmp' and s.startswith(f'dword ptr [{PHASE:#x}], ')
        ]
        == [7, 8, 9, 10, 15],
        'restart cases',
    )
    return lines


def report(c, motions, rx, tx, record, check):
    count = routes(c, rx, tx, record)
    loose_ball.verify_queue(c, motions)
    loose_ball.verify_return(c)
    publish(
        'restarts.md',
        [
            '# 得分、撲球、違例之後怎麼再開球',
            '',
            '[讀秒到結果頁](../match.md) · [兩座鐘](clocks.md) · [比分](scoring.md) · [節間](periods.md) · [場上讀寫差異](../peer.md)',
            '',
            '以下 `H` 是 Host，`L` 是 Game 邏輯層；`M` 是共用物件 +4760，`S` 是進攻秒數。`11B6084` 的階段、L+128、角色 +1500、球 +1272 是**不同位置**。位移十進位，虛表槽自 0 起。',
            '',
            '## 6702 的兩次人選',
            '',
            '在 [A481F0 得分分支](scoring.md) L839678–839697，用得分者球員資料 +32 作排除的隊碼。選到非空才把首 DWORD 放入 H+1564，然後寫階段 5、待判時設 H+204=3，進 A47360。這裡未保證每個 ID 在每個模式下都有候選。',
            *table('M', '第一輪選取', '階段 5 的 H+204 到期（L840462–840483）'),
            row(
                '0',
                '580C20：異隊，內部重查 M，非 1 由 AEAA00 餘 3 取非空候選。不能拿另一臂的 +64 最大值套入',
                '重給 3、→2、6601(6)',
            ),
            row(
                '1',
                '580D60：異隊，+64（傳球欄）減 10 × 平面距離；M=1 取比較結果。起值 0、索引 0，以 ≥ 更新，負值全不入圍時仍可能回第 0 筆',
                '重給 3 再改 2、→2、6601(6)',
            ),
            row('2', '580BA0：第一位異隊且球員 +937 非零。未看距離', '重給 3，這一段不進 2；另有下述途徑'),
            '',
            '`580D60` 的基準點是管理物件 +184 或 +180 所指物件的 +1840 作 X，Y/Z 置零（L281617–281657），不是球座標。`580C20` 自己在 M=1 才取 +64 比較結果（L281558–281581）。',
            '',
            '### 全場另一輪：H+1712 不一定等於 H+1564',
            '',
            '1. A47360 L839292–839308 要 M 非 0、1 且 A577F0（11B6080）非零。C 的 `v9` 看不出來源；PE `A474B1–D2` 以 H+1564 查球員，把其 **+32** 放上堆疊。再取 H+280 球 v35 的向量，傳 `5808B0`。',
            '2. L281422–281470 先將輸入 Y 歸零；同隊碼、角色 +1428 非零才算第一次距離。起值 1000，以嚴格小於更新，等距保留先到。人碼仍為 0 才拿掉 +1428 條件再找。角色 v35 回傳的 Y 未在這段清零。把 `(1,0.5f)` 加到所選球員 +820 的容器，首 DWORD 存 H+1712。',
            '3. v3 先 `A48EFC → A45CB0`，M 非 0、1 且階段 5，有球員 +836 非零、容器空、角色 +1448=1 時也可補同一筆；再 `A48F0E → A45EA0`，M≠1 才逐筆減 Δ。到 ≤0、首值 1 走 `A45FFF → A4B9C0`，處理後有 A59B40 移除。0.5 是起值，不保證只安排一次。',
            '4. A4B9C0 還查階段 5。角色 +1448 寫 1，`A4BA8B → A4BC00` 建 6500：球員碼、1、角色 v35 三值、0.0、球 v35 三值，`d,i,f×7` 共 36 B（不含外層標頭）。',
            '',
            '### 6500 和 1013 不走同一佇列',
            *table('Game 分派', 'L+1024 起的暫存 Q', '進入 A179A0 消費'),
            row(
                '6500 A27418 → A25270',
                'Q+0 人碼、+12 與 +24 兩個向量、+72 單值；第二欄經 A089D0 寫 Q+76',
                'A2745F 放 L+52；先看 L+68，再按 Q+76，最後 A17CCD 移除',
            ),
            row(
                '1013 A25B6B → A1B970',
                'Q+0 人碼、+80/+84 碼對、+88 第四 byte、+12 X/0/Z；是輸出位置，不是傳輸位移',
                'A25C4B 放 L+28；L+44 非零按 Q+80，見場上動作佇列',
            ),
            '',
            '`A1A530` L820096–820122 建數筆資料，L+124 指向的容器初態 1、計數 0。`A089D0`：狀態 0 直接回 0；否則查不到記錄也改 0，查到才經 A0A190。插入候選 A08AD0 未見 E8 直接來源，**不能把 6500 第二欄 1 直接解作 Q+76=1**，也未排除間接初始化。',
            '',
            'L+128 不為 2、4 才到 L819118–819169。Q+76=2 走 4DB1E0；=0 走 `A17C47 → 4DB210`：球員 +836=1、球狀態 2，球 v48 收第二向量，角色 +1212 起收第一向量，`52CF00(2,25)` 一般選名 `N_RUN_1`。不是收到 6500 就必定執行某一臂。',
            '',
            '## 1013 的第四個 byte',
            '',
            'L206823–206846 `4E1910` 先要求 `5813C0` 成立，再看 L+128=1 **或** 球員 +836 非零，才呼叫 L v26。Game／PlayGround 為 A1B740，Practice 為 9912B0。前者 L820604–820631 有替換人碼的分支；四個 byte 之後按 `11B6A68` 取 X、Z 兩個 float 或兩個短值。以下直接呼叫的末參數流到第四欄，不是加分值。',
            *loose_ball.calls(c, motions, record),
            '',
            '- `4D18A0` L199819–199822 的球 2、角色 +1444=2 或 3、球員 +680 非零有一路到 `4C86C0`；還要過 L195780–195800 的動作與 v85(12) 等條件。球 2 的 Y 上限 1.2f（球 +1348 非零改 0.9f）；不超過才看 XZ 距離。`4C8B59–6F` 是 **53A560 回傳值 < 2.4f** 才走末參數 1。C L195877 寫成常數比較會漏掉此路。球 3 列僅列函式內分支，不由此倒推上游可達。',
            '- `4C8DF0` L195960–195975 另一選法：動作 1/2、v85(12)、Y≤1.8f、球 2；距離小於 `float(球員+80 × 0.03)` 才取 1。[抄截欄與 x87](../gameplay.md) 已核對 `53A560`。兩條可選一樣的 `23:4` 卻給不同末參數。同樣只比較有效有限值。',
            '- `loose-ball.tsv` 按 49 個 E8 實體點列參數，包含 `4DF47F xor eax,eax → 4DF481 je 4DF610` 由入口跳過的 5 點；不是動畫種類或撲球次數。',
            '',
            '### 回到 Host',
            '',
            '`A56980` L845043–845139 先看 H+128，非零可清第四欄。第四欄為 1 才進入以下判斷，末尾另有同號交付，不能假設轉交的是原值。',
            *table('條件', 'Host 可見效果'),
            row('階段 5、M=2、人碼=H+1712', 'H+204=3、→6、A46070 建 6619(d)。Game A31C90 只見取值'),
            row('階段 5、M=0/1 或 M=2 人碼不符', '有把第四欄改成 0 的路徑；非零 M 而人碼不符還有 11B65C0=2'),
            row('不是階段 5', '改 H+188、查兩筆記錄 +8；都不是 −1 且不同才重設 S（M=2 給 24，否則 20）'),
            row(
                '階段 6 後來到期',
                '→1；依 H+1712 清球員 +836 和 +820 容器，A48800、6602，M=2 另直接進 A48660 建 6625',
            ),
            '',
            'Game L825337–825348 的第四值非零才呼叫 `A17310(…,1013)`，和是否放 L+28 分開。以上不是把所有 1013 限於發球。',
            '',
            '## 三秒：Game 進出訊號與 Host 倒數',
            '',
            'L818214–818259 前提 `11B6804=1`、管理物件 +504=1（見 [32112](periods.md)）、A577F0 或 L+879 非零、球 +1342 非零。`A17310` L818726–818738 有將角色 +1808 起向量寫 L+356 起的路徑。令 `bx=L+356, bz=L+364`，`A15670` 用角色 +1212、+1220 作 x、z。',
            '',
            '**同時**滿足 `bz−2 < z < bz+2` 及 `bx≥0 ? x>bx−4.25 : x<bx+4.25` 才入列。X 僅一側，不是以參考點為中心的封閉矩形。先看類別 1 是否至少有一人，再數類別 2（球 4 才能超過兩人）；不是數所有同隊角色。',
            *violations(c),
            '',
            '6627 → A4CAA0：H+172=1、+176=3、+180=0。6628 → A4CAD0：首旗清、同樣重設，另建 6629。`A4A9B0` 一般臂 L840610–840658 還要球 1 或 4 且 H+1622 非零；條件掉了而 H+172 仍設也會清並建 6629。',
            '',
            '倒數起點可建 6631(3)；H+180 加 Δ 嚴格 >1 歸零，遞減再建 6631。**從 1 減到 0 會再走一次 6631(0)**（A4AB36、A4AB65），重置 +176、換人、階段 15、6630。這段不能算成三個網路封包。Game A367C0 另有 F & 0x10 的門；A364C0 會清 L+1224。',
            '',
            '## 過半場、回場與復位',
            '',
            '- Game `A17310` L818781–818804 有隊碼變化或先前 1017 等條件，再看球員 +836、共用 +4821 和本機旗標等，才可能建 6625。Host A48660 設 `11B6083=1`、清 `11B6094` 並建同號；6612 → A48700 則關閉、清累加並建同號。',
            '- 例 `486F40` L166463–166500 還有角色種類 1、L+128=1、5813C0 與動作的複合門。`11B604C` 為 2 或 0，隊碼 0 且 X>0 或非零隊碼且 X<0 → 改 3、建 6612；原為 3 且位置在反側 → 改 0、**C→H 6619 無直接欄**。不是前面的 H→C 6619(d)。',
            '- Host A485D0 階段非 8 才建 6618、寫 8、S=20 並依 580BA0 換人。另一路 A4A9B0 L840699–840720，啟用中且累加 **>8**，此時 H+1564 對應隊碼 0 且 X<0，或非零且 X>0，才建 6614、清累加和啟用、階段 9，重設 S 並換人。X=0 不符合。',
            *reasons(c),
            '',
            '階段 10 有共用處理，但 [11B6084 直接寫點](clocks.md) 未見 10，A47AF0（6615）也未見 E8 直接來源。不可僅靠音效名宣稱有完整五秒判定。',
            '',
            'L840402–840435 這五種都等 H+204 到期才進 2；6600／6601 首值是各自的分支碼，並非直接傳階段號。第二欄都來自 A58FF0，後續分別是隊別候選與比較值，或人數與條件式逐人段（[6601 寬度](../peer.md)）。Game A31CB0、A32A90 有寫 L+912；後者還查 L+957。',
            '',
            '不是收尾的階段 2，L840329–840355 有場景倒數 ≤0 才進 4 的路徑，常見 H+204=3，M=1 且 H+252=0 的一臂為 1.5。階段 4 還分 H+244、+246 等，L840358–840396 到期才回 1、6602；不保證固定等待秒數。',
            '',
            f'`match-routes.tsv` 由 [場上索引](peer.md) 的 {len(IDS)} 個 ID 依方向交叉，保留 {count} 條建構端與接收層配對、呼叫 PC 及虛表槽。寫讀軌跡不是單一路徑長度，也不表示所有層都實際互通。工具：[restarts.py](../../tools/audit/restarts.py) · [loose_ball.py](../../tools/audit/loose_ball.py)。',
        ],
        check,
    )
