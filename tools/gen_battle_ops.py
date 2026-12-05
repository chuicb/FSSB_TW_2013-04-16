#!/usr/bin/env python3
"""把 1003–1047 這批「對戰動作」封包的**結構規律**整理出來
→ `tools/battle_ops.json`

## 這批 opcode 的共通結構

全部都長這樣：

    u8 × k   （k = 2..8，開頭固定是「玩家 id / 動作類型 / 子類型 …」）
    [+ 座標 × m]   （m = 0, 2, 3, 5, 8, 9）

- **m = 2** → 2D 位置：讀取端只讀兩個值寫進 `a7[0]`、`a7[2]`，
  並把 `a7[1] = 0.0` 固定寫 0。也就是 (x, y) 平面上、(x, z) 兩軸。
- **m = 3** → 3D 位置（x, y, z）。
- **m = 5 / 8 / 9** → 多點資料（軌跡、路徑、多個接觸點）。
- **m = 0** → 純事件（u8×2，第二個是玩家 id）。

## 為什麼不能給出「這是投籃 / 這是傳球」這種名字

這些函式是 `CLogicLayer_Game` / `CLogicLayer_GamePractice` 的**虛擬方法**，
在靜態碼裡沒有任何直接呼叫者（vtable 是執行期填的），handler 內也沒有
字串。所以「哪個 UI 動作觸發哪個 opcode」無法從靜態分析確定 ——
硬取名字會是編的。

可以確定的是**結構**，而結構已經足夠讓伺服器正確地解析、重組、轉發。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

OPS = ['1003', '1004', '1007', '1008', '1009', '1011', '1012', '1013', '1015',
       '1016', '1017', '1018', '1019', '1020', '1021', '1022', '1023', '1024',
       '1025', '1026', '1038', '1039', '1040', '1041', '1042', '1043', '1044',
       '1045', '1046', '1047']

# 已從讀取端確認的語意
CONFIRMED = {
    '1009': {'handler': 'sub_A24DB0',
             'note': '讀取端只讀 2 個座標並把 a7[1] 寫 0 → 2D 事件位置'},
    '1004': {'handler': 'sub_A24A60',
             'note': '同 1009，2 座標 + a5[1] = 0'},
    '1045': {'handler': 'sub_A1DE50', 'note': 'u8×2，第二個是玩家 id'},
    '1047': {'handler': 'sub_A41090', 'note': 'u8×2；第二個 u8 拿去 sub_581290 查玩家'},
    '1046': {'note': 'u8×2，同 1045/1047 家族'},
}


# 由 tools/check_battle_ops.py 從讀取端驗證出的「有 2D pin」的 opcode
CONFIRMED_PINNED = {
    '1007', '1016', '1020', '1022', '1023', '1024', '1026',
    '1038', '1039', '1040', '1042', '1044',
}


def main():
    d = json.load(open(os.path.join(HERE, 'spec_fields.json')))
    cm = json.load(open(os.path.join(HERE, 'c2s_map.json')))
    out = {}
    for op in OPS:
        e = d.get(op)
        if not e or not e.get('c2s'):
            continue
        var = e['c2s'][0]['variants'][0]
        types = [t for t, _ in var['fields']]
        k = types.count('u8')
        m = types.count('u16') + types.count('f32')
        n32 = types.count('i32') + types.count('u32')

        # 座標的語意由 check_battle_ops.py 從讀取端驗證：
        #   某個指標被寫 [0] 與 [2]、並把 [1] 固定寫 0 → 那一組是 2D 位置
        #   剩下的浮點數是「額外的量」（速度、面向、角度…）
        pinned = (op in CONFIRMED_PINNED)
        if m == 0:
            kind = '純事件（無座標）'
        elif m == 2:
            kind = '2D 位置（x, z；y 恆 0）'
        elif m == 3 and pinned:
            kind = '2D 位置 + 1 個額外浮點'
        elif m == 3:
            kind = '3D 位置（x, y, z）'
        elif pinned:
            kind = f'2D 位置 + {m - 2} 個額外浮點'
        else:
            kind = f'{m} 個座標（多點資料）'

        out[op] = {
            'senders': (cm.get(op) or {}).get('senders', []),
            'u8_count': k,
            'coord_count': m,
            'u32_count': n32,
            'kind': kind,
            'compressed_len': sum({'u8': 1, 'u16': 2, 'u32': 4, 'i32': 4, 'f32': 4}[t]
                                  for t in types),
            'raw_len': sum({'u8': 1, 'u16': 2, 'u32': 4, 'i32': 4, 'f32': 4}[t]
                           for t in [('f32' if t == 'u16' else t) for t in types]),
        }
        if op in CONFIRMED:
            out[op].update(CONFIRMED[op])

    json.dump(out, open(os.path.join(HERE, 'battle_ops.json'), 'w'),
              indent=1, ensure_ascii=False, sort_keys=True)

    from collections import Counter
    g = Counter((v['u8_count'], v['coord_count'], v['kind']) for v in out.values())
    print(f'整理 {len(out)} 個對戰動作 opcode')
    for (k, m, kind), n in sorted(g.items()):
        print(f'  u8×{k} 座標×{m}  {kind}  ×{n}')


if __name__ == '__main__':
    main()
