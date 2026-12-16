"""6017 list lifetime. A marked member still has a node, a lookup key and possibly a role."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import calls, sends
from room_probe import document
from room_roster import size6017

TABLES = {
    'room-members': 'function Cline operation firstVA secondVA rule',
    'room-member-ops': 'operation Cline gateVA lookupVA importantVAs effect',
    'room-mark-example': 'step operation name found bytes nodes marked unmarked count0 count1 chiefA chiefB teamB deleted',
    'room-team-flag': 'layout4760 nodes flag6970 flag6B20 value1632',
    'room-roster-tail': 'gate callVA target Cline id sendVA',
}


class Member(NamedTuple):
    name: str
    team: int
    slot: int
    chief: int = 0
    status: int = 0  # R+704, compared with 1
    marked: bool = False


def count(members, team=-1):
    return sum(not r.marked and (team == -1 or r.team == team) for r in members)


def chief(members, name):
    return next((r.chief for r in members if r.name == name), 0)


def change(members, op, member=None):
    """Projection on six fields, for unique, short example names. Ignore actor and UI effects."""
    require(op in range(5) and (member is not None) == (op in (1, 2, 3)), 'member operation')
    require(len({r.name for r in members}) == len(members), 'unique names in example')
    if op == 0:
        return [r._replace(marked=True) for r in members]
    if op == 4:
        return [r for r in members if not r.marked]
    out = list(members)
    i = next((i for i, r in enumerate(out) if r.name == member.name), None)
    if op == 1:
        current = member._replace(marked=False)
        if i is None:
            out.append(current)
        else:
            out[i] = current
    elif i is not None:
        if op == 2:
            out[i] = member._replace(marked=out[i].marked)
        else:
            del out[i]
    return out


def flag1632(layout, n, flag6970, flag6b20):
    """For M=1 only. n is I+4496, not 834A00(-1)."""
    require(n >= 0, 'node count')
    if layout == 2 and n == 5:
        return True
    if flag6970:
        return layout in (0, 1, 2) and n >= 1
    return layout in (0, 1) and (flag6b20 == 1 or n == 3)


def methods(c, record):
    instructions(
        c,
        {
            0x64D2CB: 'add ecx, 0x24',
            0x64D2CE: 'call 0x5bd8a0',
            0x64D32F: 'call 0x64d350',
            0x64D35A: 'mov dword ptr [eax + 0x10], 0',
            0x64D36E: 'mov dword ptr [edx + 0x2d0], 0',
            0x64D390: 'mov byte ptr [edx], 0',
            0x64D402: 'mov dword ptr [eax + 0x2b8], 0',
            0x64D44F: 'mov dword ptr [ecx + 0x2e0], 0',
            0x5A8993: 'mov ecx, dword ptr [eax + 0x118c]',
            0x5A89F7: 'add edx, 8',
            0x5A8A04: 'add ecx, 1',
            0x5A8A08: 'call 0xfe0dc6',
            0x5A8A17: 'add eax, 8',
            0x5A8A1E: 'xor eax, eax',
            0x5A7FF6: 'mov ecx, dword ptr [eax + 0x118c]',
            0x5A809E: 'call 0xfe0dc6',
            0x5A80B4: 'call 0x5a8180',
            0x5A80B9: 'xor al, al',
            0x5A8162: 'add ecx, 0x118c',
            0x5A8168: 'call 0x5be530',
            0x5A816D: 'mov al, 1',
            0x5BE558: 'call 0x5bfd00',
            0x5BFD21: 'call 0x5c1190',
            0x5BFD66: 'add eax, 1',
            0x5BFD6C: 'mov dword ptr [ecx + 4], eax',
            0x5C11C1: 'push 1',
            0x5C11C3: 'call 0x5c4d40',
            0x5C4D68: 'imul eax, eax, 0x424',
            0x5C11ED: 'add edx, 8',
            0x5C11F8: 'call 0x5c4cc0',
            0x5C4D05: 'call 0x5c74a0',
            0x5C74D0: 'mov byte ptr [eax], dl',
            0x5C74DB: 'add ecx, 1',
            0x5C74F9: 'mov byte ptr [ecx + 0xe], al',
            0x5A8B7C: 'mov ecx, dword ptr [eax + 0x1190]',
            0x5A8B8E: 'mov eax, dword ptr [edx + 0x118c]',
            0x5A8BB1: 'add eax, 8',
            0x5A8BD9: 'mov ecx, dword ptr [eax + 0x1190]',
            0x5A8BEF: 'mov edx, dword ptr [ecx + 0x118c]',
            0x5A8C3B: 'add eax, 8',
            0x5A8C5C: 'mov ecx, dword ptr [eax + 0x1190]',
            0x5A8D3B: 'add ecx, 1',
            0x5A8D3F: 'call 0xfe0dc6',
            0x5A8DB4: 'call 0x5be570',
            0x5BE5E3: 'sub edx, 1',
            0x5BE5E9: 'mov dword ptr [eax + 4], edx',
            0x834889: 'cmp dword ptr [ebp + 8], 0',
            0x83488D: 'jne 0x8348da',
            0x8348AE: 'add ecx, 0xfd9',
            0x8348D0: 'call 0x5a8980',
            0x8348F9: 'call 0x5a8980',
            0x834907: 'xor eax, eax',
            0x83490E: 'mov eax, dword ptr [ecx + 0x2e0]',
            0x834A35: 'call 0x5a8b70',
            0x834A46: 'call 0x5a8bc0',
            0x834A57: 'movzx ecx, byte ptr [eax]',
            0x834A5C: 'jne 0x834a83',
            0x834A5E: 'cmp dword ptr [ebp + 8], -1',
            0x834A72: 'mov ecx, dword ptr [eax + 0x10]',
            0x834A75: 'cmp ecx, dword ptr [ebp + 8]',
        },
    )
    lines = table('函式', 'C 行', '操作', '兩個檢查位置', '規則')
    for fn, line, kind, a, b, rule in (
        (
            0x64D2A0,
            383227,
            '暫列',
            0x64D2CE,
            0x64D32F,
            '先處理 +36，再由 64D350 清首 byte、隊、角色、槽、chief 等',
        ),
        (0x5A8980, 301694, '依名查', 0x5A8A08, 0x5A8A17, 'strcmp(節點+9, 名字)，回節點+8 或 0'),
        (0x5A7FD0, 301526, '以暫列加入', 0x5A80B4, 0x5A8168, '自身也比名；同名複製回 0，新增回 1'),
        (0x5BFD00, 314758, '插入', 0x5BFD21, 0x5BFD6C, '5BE530 以表頭為位置，插在它之前並增加計數'),
        (0x5A8B70, 301731, '第一列', 0x5A8B7C, 0x5A8BB1, 'I+4496 為 0 不取，否則用 I+4492 的首節點'),
        (0x5A8BC0, 301744, '下一列', 0x5A8BD9, 0x5A8C3B, '先加索引並比計數，從頭往後走'),
        (0x5A8C50, 301760, '節點數', 0x5A8C5C, None, 'I+4496，未扣標記'),
        (0x5A8C70, 301783, '刪除', 0x5A8D3F, 0x5A8DB4, '按名命中呼 5BE570，非表頭節點減計數'),
        (
            0x834880,
            593097,
            '角色值',
            0x8348AE,
            0x83490E,
            '引數空指標用 I+4057，否則查指定名；有 R 回 R+736，缺回 0',
        ),
        (0x834A00, 593160, '按隊計數', 0x834A57, 0x834A72, '只計 R 首 byte 為 0 的列，−1 不限隊，其餘比 R+16'),
    ):
        require(c.fn(line) == fn and c.fn_at(a) == fn and (not b or c.fn_at(b) == fn), f'{fn:X}: member method')
        pair = f'{a:X}' + (f', {b:X}' if b else '')
        record('room-members', f'{fn:X}', line, kind, f'{a:X}', f'{b:X}' if b else None, rule)
        lines.append(row(f'{fn:X}', line, kind, pair, rule))
    return [
        '## 一張串列，兩種人數',
        '',
        '**節點不是 R。** `5C11C1 → 5C4D40` 這條配置路徑用 1×1060 B，`5C11ED` 加 8 才交給複製函式，`5C74D0` 複製首 byte，名字從 R+1 開始。不用配置大小推算接收長度。',
        *lines,
        '',
        '`834880` 沒有 `834A00` 那個首 byte 過濾。它回 0 可能是查無名字，也可能是查到且欄值為 0。`iChief` 有 1、2 兩套圖，見[畫面](room-panel.md)。',
    ]


def effects(c, record):
    instructions(
        c,
        {
            0x813D2D: 'mov byte ptr [edx], 1',
            0x813D32: 'jmp 0x816499',
            0x813DBA: 'mov byte ptr [ecx], 0',
            0x813E17: 'cmp ecx, 1',
            0x813E52: 'push 0x788',
            0x813E78: 'call 0x903e20',
            0x813EA8: 'mov dword ptr [edx + 0x2d0], eax',
            0x81577C: 'cmp dword ptr [ecx + 0x850], 0',
            0x815797: 'mov dword ptr [edx + 0x850], 0',
            0x815F5D: 'je 0x8160d1',
            0x815F7E: 'cmp dword ptr [ebp - 0x6a4], 0xa',
            0x815F91: 'cmp dword ptr [edx + 0x4cc], 5',
            0x815F9A: 'cmp dword ptr [ebp - 0x6a4], 5',
            0x815FC9: 'cmp eax, dword ptr [edx + 0x2d0]',
            0x815FD1: 'push 0',
            0x815FDC: 'mov ecx, dword ptr [ebp - 0xba4]',
            0x815FE2: 'mov ecx, dword ptr [ecx + eax + 0x118]',
            0xB9331A: 'mov eax, dword ptr [eax + 0xb4]',
            0xB9333F: 'mov dword ptr [eax + 0xb4], ecx',
            0x81609B: 'mov dword ptr [ecx + 0x2d0], 0',
            0x8161F4: 'movzx eax, byte ptr [edx]',
            0x8161F9: 'je 0x8162c9',
            0x816258: 'mov dword ptr [eax + 0x2d0], 0',
            0x816265: 'add ecx, 1',
            0x81639E: 'jmp 0x816300',
            0x8163FB: 'cmp dword ptr [edx + 0x4cc], 5',
            0x816402: 'je 0x81640f',
        },
    )
    calls(
        c,
        {
            0x5A8B70: (0x813D0B, 0x8161CE),
            0x5A8BC0: (0x813D1C, 0x8161DF),
            0x64D2A0: (0x813D47,),
            0x5A8980: (0x813DA2, 0x813E4A, 0x8157F4, 0x815F4B),
            0x5A7FD0: (0x813E0F,),
            0x837170: (0x815013, 0x815964),
            0x830890: (0x815EA3,),
            0x831840: (0x815EAE,),
            0xB93310: (0x815FBE,),
            0xB93330: (0x815FE9,),
            0x5A8C70: (0x8160CC, 0x816399),
            0x445920: (0x81626F,),
            0x844470: (0x8162A4,),
            0x82C7A0: (0x8163F0,),
            0x829260: (0x81640A,),
            0x837620: (0x816415,),
        },
    )
    witnesses(
        c,
        {
            579305: '*',
            579320: '5A8980',
            579325: 'DGrpActor',
            579924: '532',
            579955: '837170',
            580102: 'v246',
            580124: 'SetCharacter(NULL)',
            580177: 'm',
            580193: '844470',
            580212: '5A8C70',
            580245: '1',
        },
    )
    lines = table('操作', '比較 VA', '查名 VA', '節選 VA', '在名單上的動作')
    for op, line, gate, lookup, sites, note in (
        (0, 579289, 0x813CFE, None, '813D2D', '遍歷，把首 byte 標成 1，不刪節點'),
        (
            1,
            579293,
            0x813D37,
            0x813DA2,
            '813DBA,813E0F,813E4A,813EA8',
            '舊列清標；新增分支再查名、設 R+720，兩路都可寫隊',
        ),
        (
            2,
            579916,
            0x815724,
            0x8157F4,
            '815950,815964,815E97,815EA3,815EAE',
            '命中才續讀；換隊才到 837170，chief 存在其後。未見清標',
        ),
        (
            3,
            580109,
            0x815F01,
            0x815F4B,
            '815FBE,815FE9,81609B,8160CC',
            '命中：比畫框角色、清對應框、處理角色、按名刪除',
        ),
        (4, 580172, 0x8161AB, None, '8161F4,816258,8162A4,816399', '收集仍有標記的名字，第二圈才逐名刪除'),
    ):
        for pc in (gate, *(int(p, 16) for p in sites.split(','))):
            require(c.fn_at(pc) == 0x813C60, f'6017 operation {op}')
        record('room-member-ops', op, line, f'{gate:X}', f'{lookup:X}' if lookup else None, sites, note)
        lines.append(row(op, f'{gate:X}', f'{lookup:X}' if lookup else '–', sites, note))
    return [
        '## 同名更新未必清標',
        *lines,
        '',
        '- 2 在查名**前**還有 S+2128 測試：`81577C` 比 0，chief 為 1 或 2 時 `815797` 寫回 0。不要誤讀成設 1 或直接換房主。',
        '- 3 的畫框 S+280+72i，在 M=5 看最多六格，其他十格。C 對讀函式的猜名不可靠；`B93310 / B93330` 實際讀寫同一個 +180。',
        '- 4 有另一組重畫點，`8163F0` 在 M=1…4，`81640A` 在 M≠5；另有 `816415`。不能因而排除共用尾段的再次重畫。',
    ]


def sequence(record):
    a = Member('A', 0, 0, 1)
    b = Member('B', 1, 0)
    entries = [a, b]
    lines = table('步', '操作', '查名', '節點', '有標記', '未標 0:1', 'A/B 的 chief', 'B 隊', '刪除')
    for i, (op, r) in enumerate(
        (
            (None, None),
            (0, None),
            (1, a),
            (2, Member('B', 0, 1, 2, 1)),
            (2, Member('C', 1, 0)),
            (4, None),
            (1, b),
            (3, a),
        )
    ):
        before = [x.name for x in entries]
        name = r.name if r else None
        hit = name in before if name else None
        length = None
        if op is not None:
            entries = change(entries, op, r)
            length = size6017(op, matched=hit)
        names = [x.name for x in entries]
        marked = csv(x.name for x in entries if x.marked)
        deleted = csv(x for x in before if x not in names)
        left, right = count(entries, 0), count(entries, 1)
        ca, cb = chief(entries, 'A'), chief(entries, 'B')
        team = next((x.team for x in entries if x.name == 'B'), None)
        record(
            'room-mark-example',
            i,
            op,
            name,
            int(hit) if name else None,
            length,
            csv(names),
            marked,
            count(entries),
            left,
            right,
            ca,
            cb,
            team,
            deleted,
        )
        lines.append(
            row(
                i,
                op if op is not None else '初始',
                name or '–',
                csv(names),
                marked or '–',
                f'{left}:{right}',
                f'{ca}/{cb}',
                team if team is not None else '–',
                deleted or '–',
            )
        )
    return [
        '## 反例：剛換隊的 B 仍會在操作 4 被刪',
        '',
        '只投影名字、隊、槽、chief、R+704、首 byte。A、B 是合成名字，操作 1 取 n=0，操作 2 給 B 的隊 0、槽 1、chief 2、R+704=1。示範各臂的組合，不是已知時序。',
        *lines,
        '',
        '第 3 步兩個節點都在隊 0，`834A00(0)` 卻只有 1。`834880("B")` 仍回 2。第 4 步找不到 C，該臂不插入。第 5 步只刪 B。若第 3 步改成操作 1，就不再得到相同刪除結果。',
    ]


def tail(c, record):
    instructions(
        c,
        {
            0x81649F: 'cmp dword ptr [edx + 0x4cc], 1',
            0x8164CF: 'call 0x5a8c50',
            0x8164DA: 'mov dword ptr [ecx + 0x65c], eax',
            0x8164E6: 'mov byte ptr [edx + 0x660], 0',
            0x816524: 'cmp dword ptr [ebp - 0xb68], 2',
            0x816533: 'cmp dword ptr [eax + 0x65c], 5',
            0x816542: 'mov byte ptr [ecx + 0x660], 1',
            0x816549: 'cmp dword ptr [0x11b6970], 0',
            0x81659C: 'cmp dword ptr [edx + 0x65c], 1',
            0x8165EF: 'cmp dword ptr [eax + 0x65c], 1',
            0x81663E: 'cmp dword ptr [eax + 0x65c], 1',
            0x81664D: 'mov byte ptr [ecx + 0x660], 1',
            0x816659: 'cmp dword ptr [0x11b6b20], 1',
            0x8166EC: 'mov byte ptr [edx + 0x660], 1',
            0x81673E: 'cmp dword ptr [eax + 0x65c], 3',
            0x81678D: 'cmp dword ptr [eax + 0x65c], 3',
            0x81679C: 'mov byte ptr [ecx + 0x660], 1',
            0x8167A3: 'cmp dword ptr [0x11b69f8], 0',
            0x8167AA: 'je 0x8167c6',
            0x8167B2: 'cmp dword ptr [edx + 0x4cc], 0',
            0x8167B9: 'jne 0x8167c6',
        },
    )
    for layout, n, f, g in product(range(3), (0, 1, 2, 3, 4, 5), (0, 1), (0, 1)):
        record('room-team-flag', layout, n, f, g, int(flag1632(layout, n, f, g)))
    lines = table('條件', 'C 行', '呼叫', '目標', 'ID')
    sends(c, {0x83F350: (7096, 0), 0x5EC4B0: (6200, 0)})
    for i, (pc, fn, op, send) in enumerate(
        (
            (0x8167C1, 0x83F2F0, 7096, 0x83F350),
            (0x8167CC, 0x5EC450, 6200, 0x5EC4B0),
            (0x8167D7, 0x829260, None, None),
            (0x8167E2, 0x82BA60, None, None),
            (0x8167ED, 0x842810, None, None),
            (0x8167F8, 0x839AA0, None, None),
        )
    ):
        calls(c, {fn: (pc,)})
        line = 580297 + i
        witnesses(c, {line: f'{fn:X}'})
        gate = '11B69F8≠0 且 M=0' if i == 0 else '到共用尾段'
        record('room-roster-tail', gate, f'{pc:X}', f'{fn:X}', line, op, f'{send:X}' if send else None)
        lines.append(row(gate, line, f'{pc:X}', f'{fn:X}', op or '–'))
    return [
        '## 共用尾段不是又一筆成員',
        '',
        'M=1 用 `5A8C50` 的節點數寫 S+1628，清 S+1632。I+4760=2 且五節點先置 1。以下三支只會追加置 1：',
        '',
        '1. `11B6970≠0`：版型 0、1、2 且至少一節點。',
        '2. 否則若 `11B6B20=1`：版型 0、1，這支不比人數。',
        '3. 其餘：版型 0、1 且恰三節點。',
        *lines,
        '',
        '兩個送點本文皆空。呼 `829260` 在 `82BA60` 之前，與 [4010](room-settings.md) 不同。表僅列共用尾段的直呼，沒有把可能的後續畫面動作或回覆算進來。',
    ]


def report(c, sc, record, check):
    document(
        'members',
        '節點、標記與計數｜查得到不代表算進人數',
        (
            methods(c, record),
            effects(c, record),
            sequence(record),
            tail(c, record),
        ),
        check,
    )
