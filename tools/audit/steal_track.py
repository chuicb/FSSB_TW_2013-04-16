"""A file key at a marker, the skinned ORIGIN and the projected BALL are three different observations."""

import origins
from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import census, string
from passing_probe import indexed
from steal_clips import candidates
from steal_probe import document, number
from step_spatial import fmt

TABLES = {
    'steal-track': 'group no list copy chosen clip layout part index keys hasStealIn markerOffset position sample keyOffset first xyz',
    'steal-joints': 'list group no clip k O B sameOriginAs3 sameBallAs3',
}


def checked(clip, layout):
    return origins.checked_sample(clip, layout, 'StealIn')


def verify(c):
    census(c, {0x51F550: (0x48565F, 0x962712, 0x96934E), 0x51F900: (0x485676, 0x962729, 0x969365)})
    require(tuple(indexed(c, 0x486334, i, 0x4863C4) for i in (20, 21)) == (0x485652, 0x485669), 'step groups')
    require(string(c, 0x51F578) == string(c, 0x51F928) == 'ORIGIN', 'update atom')
    instructions(
        c,
        {
            0x485524: 'sub edx, 1',
            0x48552D: 'cmp dword ptr [ebp - 0xdc], 0x36',
            0x485534: 'ja 0x48598c',
            0x485540: 'movzx ecx, byte ptr [eax + 0x4863c4]',
            0x485547: 'jmp dword ptr [ecx*4 + 0x486334]',
            0x485653: 'fld dword ptr [ebp + 8]',
            0x48565F: 'call 0x51f550',
            0x485664: 'jmp 0x48598c',
            0x48566A: 'fld dword ptr [ebp + 8]',
            0x485676: 'call 0x51f900',
            0x48567B: 'jmp 0x48598c',
            0x51F578: 'push 0x107e5bc',
            0x51F580: 'call 0xb323e0',
            0x51F5A2: 'call 0xb3ae20',
            0x51F5B1: 'add ecx, 0x4bc',
            0x51F5BA: 'mov dword ptr [ecx], edx',
            0x51F5BF: 'mov dword ptr [ecx + 4], eax',
            0x51F5C5: 'mov dword ptr [ecx + 8], edx',
            0x51F928: 'push 0x107e5bc',
            0x51F930: 'call 0xb323e0',
            0x51F952: 'call 0xb3ae20',
            0x51F961: 'add ecx, 0x4bc',
            0x51F96A: 'mov dword ptr [ecx], edx',
            0x51F96F: 'mov dword ptr [ecx + 4], eax',
            0x51F975: 'mov dword ptr [ecx + 8], edx',
            0x51F97B: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x51F982: 'cmp ecx, 2',
            0x51F985: 'jne 0x51f99c',
            0x51F98A: 'fld dword ptr [edx + 0x74c]',
            0x51F990: 'fadd dword ptr [ebp + 8]',
            0x51F996: 'fstp dword ptr [eax + 0x74c]',
            0xB3AE51: 'mov edx, dword ptr [ecx + 0x80]',
            0xB3AE60: 'cmp eax, dword ptr [ebp - 0xd8]',
            0xB3AE6F: 'imul ecx, ecx, 0x34',
            0xB3AE8C: 'cmp ecx, dword ptr [eax]',
            0xB3AE96: 'je 0xb3b048',
            0xB3AEA8: 'add ecx, dword ptr [edx + 0xfc]',
            0xB3AEB4: 'push 0x40',
            0xB3AEC1: 'call 0xfe0cc4',
            0xB3AECF: 'add edx, 0x24',
            0xB3AEE9: 'add eax, 0xc',
            0xB3AF0C: 'add ecx, 0x18',
            0xB3AF17: 'mov eax, dword ptr [ecx + 4]',
            0xB3AF29: 'fld dword ptr [ebp - 0x24]',
            0xB3AF2C: 'fmul dword ptr [ebp - 0x38]',
            0xB3AF38: 'fmul dword ptr [ebp - 0x34]',
            0xB3AF44: 'fmul dword ptr [ebp - 0x30]',
            0xB3AF79: 'fadd st(0), st(0)',
            0xB3AF7B: 'fmul qword ptr [0x111e380]',
            0xB3AF92: 'call 0xb1a320',
            0xB3AFA6: 'call 0xb1a31a',
            0xB3AFF0: 'fadd dword ptr [ebp - 0xd4]',
            0xB3B002: 'fadd dword ptr [ebp - 0xd0]',
            0xB3B014: 'fadd dword ptr [ebp - 0xcc]',
            0xB3B029: 'fstp dword ptr [eax]',
            0xB3B034: 'fstp dword ptr [ecx + 4]',
            0xB3B040: 'fstp dword ptr [edx + 8]',
            0xB3B046: 'jmp 0xb3b06c',
            0xB3B048: 'jmp 0xb3ae42',
            0xB3B053: 'add eax, 0xc',
            0xB3B05B: 'mov dword ptr [ecx], edx',
            0xB3B060: 'mov dword ptr [ecx + 4], edx',
            0xB3B066: 'mov dword ptr [ecx + 8], eax',
        },
    )
    witnesses(
        c,
        {
            165822: 'case 0x15:',
            165823: 'sub_51F550((_DWORD *)this, a3);',
            165825: 'case 0x16:',
            165826: 'sub_51F900(this, *(float *)&a3);',
            232405: 'v3 = sub_B323E0(&v5, "ORIGIN");',
            232407: 'sub_B3AE20((int)this, (float *)&v6, *v3);',
            232408: '*(this + 303) = v6;',
            232410: '*(this + 304) = v7;',
            232411: '*(this + 305) = v8;',
            232529: '*(float *)(this + 1868) = *(float *)(this + 1868) + a2;',
            954060: 'for ( i = 0; i < *(_DWORD *)(this + 128); ++i )',
            954062: 'if ( a3 == *(_DWORD *)(*(_DWORD *)(this + 124) + 52 * i) )',
            954064: 'nst void *)(*(_DWORD *)(this + 252) + (i << 6)), sizeof(v16));',
            954071: 'v11 = *(_DWORD *)(this + 28);',
            954072: 'v8 = v17 * v16[12];',
            954079: 'v24 = ((double)v11 / 65536.0 + (double)v11 / 65536.0) * 3.141592653589793;',
            954080: 'D3DXMatrixRotationY(v15, LODWORD(v24));',
            954081: 'D3DXVec4Transform(&v20, &v20, v15);',
            954085: '*a2 = v5;',
            954091: '*a2 = *(float *)(this + 12);',
            954093: 'a2[2] = *(float *)(this + 20);',
        },
    )


def report(c, sc, idx, steal_clips, record, check):
    verify(c)
    rows = table('表', '組號', '段', '近鍵', 'ORIGIN 三值', 'BALL 三值')
    samples = {}
    seen = set()
    for (g, n, tag), chosen in steal_clips.items():
        options, last = candidates(idx, tag, chosen.name)
        require(last == chosen, 'last match')
        for j, q in enumerate(options, 1):
            key = q.source, q.index
            seen.add(key)
            layout = sc.steal_tracks[key]
            s = checked(q, layout)
            if q is last and s is not None:
                samples[g, n, tag] = s
                rows.append(row(tag, f'{g}:{n}', q.key, s.key, fmt(s.origin.xyz), fmt(s.ball.xyz)))
            for part in ('ORIGIN', 'BALL'):
                bone = getattr(s, part.lower()) if s else None
                record(
                    'steal-track',
                    g,
                    n,
                    tag,
                    j,
                    int(q is last),
                    q.key,
                    layout.tracks,
                    part,
                    *layout.spans[part.encode()],
                    int(s is not None),
                    *(
                        [
                            s.event_offset,
                            number(s.position),
                            s.key,
                            bone.offset,
                            number(bone.first),
                            fmt(bone.xyz),
                        ]
                        if s
                        else [None] * 6
                    ),
                )
    for (g, n, tag), s in samples.items():
        ref = samples[21, 3, tag]
        record(
            'steal-joints',
            tag,
            g,
            n,
            steal_clips[g, n, tag].key,
            s.key,
            fmt(s.origin.xyz),
            fmt(s.ball.xyz),
            int(s.origin.xyz == ref.origin.xyz),
            int(s.ball.xyz == ref.ball.xyz),
        )
    document(
        'track',
        '逐步回寫的是 ORIGIN，不是 StealIn 旁邊那一鍵',
        [
            [
                '## `484EC0` 走到 `485547` 分派時',
                '',
                '* 21：`48565F → 51F550`；22：`485676 → 51F900`。兩個都用 `B3AE20("ORIGIN")` 的三個值覆寫角色 +1212/1216/1220。**只有 22:2** 再把 dt 加到 +1868，[一秒門](steal-counter.md)用的是這格。',
                '* `B3AE20` 依 +128 骨數、+124 名表、每筆 52 找名稱。取 +252 的 64 B 矩陣，平移分量乘 +36 的三軸縮放，按 +28 轉 Y 後加 +12；未找到取 +12。這裡沒有讀下表某個靜態鍵的呼叫。',
            ],
            [
                '## 可重算的原檔對照，非世界座標',
                '',
                f'從[同名候選](steal-clips.md)收 {len(seen)} 個相異檔段，這批首塊皆 61 軌，從零算 59、60。沿[撲球取樣](pick-sample.md)「`frames × fraction` 存單精度、平手取後」作比較；只對 **真的有 StealIn** 的段讀鍵，不創造替代事件。`steal-track` 也列未選副本、無標記段及檔內位移。',
                *rows,
                '',
                'M 的 21:3 與 21:5 取到相同三值，卻只有前者在[通知](steal-event.md)分支授球。F 的 21:5 連該標記也沒有。不能從球軌反推授球、初速、插值後的手部位置或[畫面連結](steal-view.md)。',
            ],
        ],
        check,
    )
