"""Separate the reported points from Host addition and from the two score copies."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_score import Copies, bonus, copies, digits
from passing_probe import indexed
from retry_host import receipt, stage
from retry_probe import document
from steal_probe import number
from step_probe import reals

TABLES = {
    'retry-score': 'case b1 b2 b3 b4 i gate H208 H212 phase6084 H184 pending6081 set204 b6603 L752 L756 L128 UI980 UI984 changed',
    'retry-check': 'case H104 G H100 H101 flag65C0 phase before6081 before184 read gate tx6603 H208 H212 after65 after6081 after184 afterPhase',
    'retry-bonus': 'case code1007 points1007 code6702 b2 b3 b4 team gate H208 H212 b6603 detail6028',
    'retry-display': 'case atGame F screen257 age L752 L756 L128 UI980 UI984 UI968 phase digits',
}


def notification(v, b3=0, b4=0):
    """Eight arguments in order, if reached, not a network encoding."""
    if not v.tx:
        return ()
    a, b = v.state.totals
    return (2, v.b2, 0, a & 255, 1, b & 255, b3 & 255, b4 & 255)


def screen(v, at_game, flag=0, locked=False, *, logic=(8, 7), ui=(8, 7)):
    if not v.tx or not at_game:
        return Copies(logic, 1, ui, False)
    return copies(v.state.totals, flag, locked, logic, ui)


def change(old, result, age):
    if result.changed:
        phase, on, keys, _ = digits(old, result.ui, age)
        return on, phase, keys
    return 0, '未開', ()


def recheck(x, start, key, g, h100, h101, flag, phase):
    """Substitute independent observations right before 6703. Do not change C2's earlier equality test."""
    h = start.h._replace(h100=h100, h101=h101, game=g, flag=flag, phase=phase)
    q = stage(start._replace(h=h, token=key), '6703')
    d = x.expiry.decision
    if d.site is None:
        return q.state.h, None
    return q.state.h, stage(q.state, '6702', b2=d.points, value=x.copied.token)


def verify(c):
    require(indexed(c, 0x686840, 1, 0x68689C) == 0x686197 and indexed(c, 0x6868F0, 1) == 0x686257, 'UI routes')
    instructions(
        c,
        {
            0xA1BEC5: 'sub edx, dword ptr [ebp + 0x34]',
            0xA1BECE: 'mov dword ptr [eax + 0x364], edx',
            0xA3769D: 'mov al, byte ptr [edx + 0x364]',
            0xA376C9: 'xor ecx, dword ptr [ebp - 0x402c]',
            0xA376CF: 'mov byte ptr [ebp - 0xd], cl',
            0xA376F7: 'call 0xc6f680',
            0xA3770A: 'call 0xc6f680',
            0xA3771A: 'call 0xc6f680',
            0xA3772A: 'call 0xc6f680',
            0xA37739: 'call 0xc6f780',
            0xA4826A: 'call 0xc6f0e0',
            0xA48276: 'call 0xc6f0e0',
            0xA48282: 'call 0xc6f0e0',
            0xA4828E: 'call 0xc6f0e0',
            0xA4829A: 'call 0xc6f1a0',
            0xA484D0: 'movzx eax, byte ptr [ebp - 1]',
            0xA484D5: 'movzx ecx, byte ptr [ebp - 2]',
            0xA484DA: 'movzx edx, byte ptr [ebp - 0xd]',
            0xA484DF: 'movzx eax, byte ptr [ebp - 0xe]',
            0xA484E7: 'call 0xa47360',
            0xA484EC: 'movzx ecx, byte ptr [ebp - 2]',
            0xA484F1: 'movzx edx, byte ptr [ebp - 0xd]',
            0xA484F6: 'movzx eax, byte ptr [ebp - 0xe]',
            0xA484FE: 'call 0xa489a0',
            0xA489EE: 'cmp dword ptr [edx + 0xc], 0',
            0xA489F7: 'cmp dword ptr [eax + 0xc], 0x80',
            0xA48A95: 'lea edx, [ebp - 0xc]',
            0xA48AAF: 'push 0x178c',
            0xA48AB4: 'call 0xc6e600',
            0xA48ABF: 'cmp dword ptr [ebp - 0xc], 0',
            0xA48AC3: 'jne 0xa48ace',
            0xA48AC5: 'cmp dword ptr [ebp - 0x2014], 0',
            0xA48ACC: 'je 0xa48ae8',
            0xA48AD6: 'push 0x178c',
            0xA48ADB: 'push 0x7d76',
            0xA48AE0: 'call 0xc6e650',
            0xA47578: 'push 0x19cb',
            0xA475A7: 'mov dl, byte ptr [ecx + 0xd0]',
            0xA475B9: 'mov cl, byte ptr [eax + 0xd4]',
            0xA4766E: 'call 0xa57890',
        },
    )
    instructions(
        c,
        {
            0xA35857: 'and eax, 0x10',
            0xA3585C: 'jmp 0xa35dcc',
            0xA35B03: 'mov dword ptr [ecx + 0x2f0], edx',
            0xA35B15: 'mov dword ptr [eax + 0x2f4], ecx',
            0xA35CAC: 'push 1',
            0xA35CBC: 'call edx',
            0xA35DC2: 'mov dword ptr [ecx + 0x80], 5',
            0x685F3C: 'movzx ecx, byte ptr [eax + 0x101]',
            0x685F45: 'je 0x68619c',
            0x686197: 'jmp 0x686838',
            0x686263: 'call 0x69c910',
            0x69C983: 'mov dword ptr [edx + 0x3cc], ecx',
            0x69C98F: 'mov dword ptr [edx + 0x3d4], eax',
            0x69C9A9: 'mov dword ptr [ecx + 0x3d0], eax',
            0x69C9B5: 'mov dword ptr [ecx + 0x3d8], edx',
            0x69C9C3: 'mov byte ptr [eax + 0x3c8], 1',
            0x69C9CF: 'fstp dword ptr [ecx + 0x3dc]',
            0x693561: 'fld dword ptr [eax + 0x3dc]',
            0x693570: 'fstp dword ptr [ecx + 0x3dc]',
            0x69362E: 'fld dword ptr [0x109048c]',
            0x69364E: 'fcompp',
            0x693655: 'jp 0x69375d',
            0x693751: 'mov byte ptr [eax + 0x3c8], 0',
            0x693760: 'fmul qword ptr [0x107ab40]',
            0x693772: 'fcompp',
            0x693779: 'jp 0x693925',
        },
    )
    reals(c, {0xA484C4: 3, 0x69362E: 0.24, 0x693760: 0.5})
    witnesses(
        c,
        {
            820795: '*(_DWORD *)(this + 868) = 0;',
            820799: '*(_DWORD *)(this + 868) = sub_439260(v16, a13) - a13;',
            832020: 'v8 = *(_BYTE *)(this + 868);',
            832022: 'v9 = *(_DWORD *)(v6 + 84) ^ *(_BYTE *)(v6 + 60);',
            832025: 'sub_C6F680((int)v7, a2);',
            832026: 'sub_C6F680((int)v7, a3);',
            832027: 'sub_C6F680((int)v7, v8);',
            832028: 'sub_C6F680((int)v7, v9);',
            832029: 'sub_C6F780((int)v7, a4);',
            839311: 'CPacketComposer::possible_ctor_or_dtor_0(v18, 6603);',
            839315: 'v17 = *(_BYTE *)(this + 208);',
            839316: 'v19 = *(_BYTE *)(this + 212);',
            839672: '*(_DWORD *)(this + 212) += v9 + v6;',
            839676: '*(_DWORD *)(this + 208) += v9 + v6;',
            839697: 'sub_A47360(this, v5, v6, v9, v10);',
            839698: 'sub_A489A0((_DWORD **)this, v5, v6, v9);',
            839858: '5 + 4740) == 0 || (result = v9, *(_DWORD *)(v9 + 12) == 128) )',
            839862: 'v6[0] = Src;',
            839863: 'v6[1] = a3;',
            839864: 'v6[2] = a4;',
            839865: 'result = sub_C6E600(6028, (char *)&v7 - (char *)v6, v6);',
            839868: 'return sub_C6E650(32118, 6028, v10, v8);',
            831264: '*(_DWORD *)(this + 128) = 5;',
        },
    )


def report(c, data, hosts, record, check):
    verify(c)
    main = table('例', '6702 第二欄', 'i', 'H', '6603 的八欄', 'L', '畫面欄')
    shown = table('到 Game', 'F', '+257', '秒', 'L+128', 'L', 'UI', '+968', '字圖參數')
    gates = table('H+104', 'G', 'H+100', 'H+101', '65C0', '階段', '6081', '結果', 'H', '判後 6081／184')
    for name, x in data.items():
        sequence = hosts[name]
        v = sequence[-1]
        s = v.state
        h = s.h
        u = screen(v, True)
        msg = (2, v.b2, 0, 0, v.value) if v.event == '6702' else (None,) * 5
        z = notification(v)
        record(
            'retry-score',
            name,
            *msg,
            v.gate,
            *s.totals,
            h.phase,
            h.hold,
            h.pending,
            int(v.set204),
            csv(z),
            *u.logic,
            u.phase,
            *u.ui,
            int(u.changed),
        )
        if name in ('先備中', '先備失', '換段後', '離手後', '殘中', '殘中退'):
            main.append(
                row(
                    name,
                    msg[1] if v.gate else '—',
                    v.value if v.gate else '—',
                    csv(s.totals),
                    csv(z) or '—',
                    csv(u.logic),
                    csv(u.ui),
                )
            )
        if name not in ('先備中', '先備失', '殘中退'):
            continue
        for arrived, f, locked, t in product(range(2), (0, 16), range(2), (0, 0.0625, 0.125, 0.25)):
            a = screen(v, arrived, f, locked)
            on, phase, keys = change((8, 7), a, t)
            record(
                'retry-display',
                name,
                arrived,
                f,
                locked,
                number(t),
                *a.logic,
                a.phase,
                *a.ui,
                on,
                phase,
                csv(keys),
            )
            if name == '先備中' and (
                (arrived, f, locked) == (1, 0, 0)
                or t == 0.125
                and (arrived, f, locked) in ((0, 0, 0), (1, 16, 0), (1, 0, 1))
            ):
                shown.append(
                    row(arrived, f, locked, number(t), a.phase, csv(a.logic), csv(a.ui), on, csv(keys) or '—')
                )
        if not v.gate:
            continue
        prior = next(a.state for a in sequence if a.event == '6612')
        for args in product((10000, 10001), (0, 40), range(2), range(2), (2, 3), (1, 5)):
            old, r = recheck(x, prior, *args)
            j = r.state.h
            record(
                'retry-check',
                name,
                *args,
                old.pending,
                old.hold,
                int(r.read),
                r.gate,
                int(r.tx),
                *r.state.totals,
                j.flag,
                j.pending,
                j.hold,
                j.phase,
            )
            if name == '先備中' and (
                args in ((10000, 40, 0, 1, 2, 1), (10000, 0, 1, 0, 3, 1))
                or sum(a != b for a, b in zip(args, (10000, 40, 0, 0, 3, 1), strict=True)) <= 1
                and args[3] == 0
            ):
                gates.append(row(*args, old.pending, r.gate, csv(r.state.totals), f'{j.pending}／{j.hold}'))
        for a, points, b, team in product((0, 1, 2, 3, 257), (2, 3), (0, 1, 257), range(2)):
            # Optional earlier 1007 only. No assertion that 11:6 was sent with 3 in the running example.
            b3 = bonus(a != 0, a, points) & 255
            end = tuple(receipt(x, b3=b3, team=team))[-1]
            detail = csv((2, end.b2, b3)) if end.tx else ''
            record(
                'retry-bonus',
                name,
                a,
                points,
                b,
                end.b2,
                b3,
                b & 255,
                team,
                end.gate,
                *end.state.totals,
                csv(notification(end, b3, b)),
                detail,
            )
    document(
        'score',
        '改投只寫 2 分，哪一層會看到 10:7？',
        [
            [
                '## 主例：H、Game、畫面不是同一份分數',
                '',
                '給 2 在隊 0、三份起分都 8:7，L+868 與當下修正碼為零，收到 6603 且兩關都過。沿[主表順序](retry-host.md)。`retry-score` 接在本次 H 最末筆，不是又處理了一次。',
                *main,
                '',
                '* `A481F0` **先清 +136 與 +132**。65C0=2 且 H+101 零，跳過讀欄；不然寫 65C0=2、清 +128。再查 b2、i=H+104、階段 1、時間。b2 先零擋，和空白不同。',
                '* 通過才加 b2+b3，寫 6084=5；6081 原非零才寫 H+204=3 秒。`A484E7` 呼 `A47360`，取雙方總分低 byte。再 `A484FE` 呼 `A489A0`，F=0／128 才試 [6028](scoring.md)，欄位是鍵、b2、b3 各擴至 DWORD，**不是** 6603 的比分。PE `A48ABF…CC` 仍可見兩個比較，未推定成功送出。',
                '* `retry-bonus` 單獨改先前 1007 的完整修正碼、分值和稍後 6702 的碼。這次 `49BDC0(1)` 不是再送 1007；`A3769D` 仍讀 L+868 的低 byte。若中途未改，早先碼 2、分值 2 可帶 b3=2，後來 b4 不參與加法。這不是主例的加值。',
            ],
            [
                '## 只換 H 讀值',
                '',
                '本表在 6703 前代入，不回頭改 C 的比較。H+264=0，`6081` 欄是 6703 後的。G=0 且 H+100=0 仍寫 +184。已讀的 6702 即使不加，也清兩位。',
                *gates,
            ],
            [
                '## 主例先備中，畫面能否跟上',
                '',
                '獨立改 **6603 接收端** 的 F、到達與畫面 +257。`A35B03/15` 覆寫 L+752/756。畫面 5 命令 1 若能過，`686263` 交兩個值，舊字來自 UI 自己。時間是 UI+988 已加過的秒，不是角色步。`retry-display` 的空白表示未開這次更新。',
                *shown,
                '',
                '`A35DC2` 在命令之後設 L+128=5。若這條回覆真的套用，不把之後的球樣本當成仍在階段 1 的輸入證據。',
            ],
        ],
        check,
    )
