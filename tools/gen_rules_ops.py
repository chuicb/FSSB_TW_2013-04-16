#!/usr/bin/env python3
"""66xx = 對戰規則／裁判系統 → `tools/rules_ops.json`

## 為什麼可以命名（和 1003–1047 不同）

這批 handler 內有**字串常數**，直接說明用途：

    call_violation_backcourt   回場違例
    call_violation_3sec        3 秒違例（禁區）
    call_violation_8sec        8 秒違例（後場）
    call_violation_5sec        5 秒違例（持球）
    call_violation             一般違例
    call_start                 比賽開始（帶比賽參數）
    call_event_xmas            聖誕活動

所以這批是**確定**的，不是猜的。1003–1047 沒有字串，所以才只能給結構。

## `call_start`（6602）的內容

    sub_A47220：
      v3  = rand() or 10000            → u32
      v5  = (rand() % 5 + 12) / 2.0f   → f32（12~16 的一半 → 6.0~8.0）
      v4  = sub_A58FF0(this)           → u32
      sub_C6F780(v6, v4); sub_C6F780(v6, v3); sub_C6F780(v6, dword_11B6078);
      sub_C6F880(v6, v5);
    與 S2C 讀取端 sub_A35060 的 [u32,u32,u32,f32] 完全吻合。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# 有字串證據的（確定）
CONFIRMED = {
    '6602': {'name': 'call_start — 比賽開始', 'evidence': 'sub_A47220 的字串 "call_start"；S2C sub_A35060 讀 u32,u32,u32,f32，與寫入完全吻合',
             'fields': 'u32 mode, u32 seed(1..10000), u32 tick, f32 half(6.0~8.0)'},
    '6606': {'name': 'call_violation — 一般違例', 'evidence': '字串 "call_violation"；S2C 空封包'},
    '6614': {'name': 'call_violation_8sec — 8 秒違例', 'evidence': '字串 "call_violation_8sec"；S2C 空封包'},
    '6615': {'name': 'call_violation_5sec — 5 秒違例', 'evidence': '字串 "call_violation_5sec"；S2C 空封包'},
    '6618': {'name': 'call_violation_backcourt — 回場違例', 'evidence': '字串 "call_violation_backcourt"；S2C 空封包'},
    '6630': {'name': 'call_violation_3sec — 3 秒違例（禁區）', 'evidence': '字串 "call_violation_3sec"；S2C 空封包'},
    '6661': {'name': '放棄比賽（T_MSG_GIVEUP）', 'evidence': '字串 "T_MSG_GIVEUP_01"/"T_MSG_GIVEUP_02"；C2S 6660 → S2C 6661（換號轉發）'},
    '5011': {'name': 'call_relax — 放鬆／就緒', 'evidence': '字串 "call_relax"'},
    '1101': {'name': 'ProcessPacket_UserLogin — 使用者登入', 'evidence': '字串 "CLogicLayer_Game::ProcessPacket_UserLogin"'},
    '1102': {'name': 'ProcessPacket_UserLogout — 使用者登出', 'evidence': '字串 "CLogicLayer_Game::ProcessPacket_UserLogout"'},
    '1103': {'name': 'ProcessPacket_UserRequest — 使用者請求', 'evidence': '字串 "CLogicLayer_Game::ProcessPacket_UserRequest"'},
}

# 從「與已知違例同構」推論的（中等信心）
BY_SHAPE = {
    '6600': ('計時／回合事件（4×u32）', '與 6601 同構，屬規則系統'),
    '6601': ('計時／回合事件（8×u32）', '8 個 u32，可能是雙方比分與計時'),
    '6603': ('8×u8 的事件（可能是球員名單狀態）', 'u8 陣列，與違例家族不同'),
    '6604': ('單一 u32 的規則事件', 'u32'),
    '6605': ('單一 u32 的規則事件', 'u32'),
    '6607': ('單一 u32 的規則事件', 'u32'),
    '6608': ('規則事件（空封包）', '與違例同構'),
    '6609': ('規則事件（空封包）', '與違例同構'),
    '6610': ('單一 u32 的規則事件', 'u32'),
    '6611': ('單一 u32 的規則事件（sub_A47180 廣播）', 'sub_A47180 寫 1×u32 後廣播'),
    '6616': ('2×u32 的規則事件', 'u32,u32'),
    '6617': ('2×u32 的規則事件', 'u32,u32'),
    '6631': ('單一 u32 的規則事件', 'u32'),
    '6640': ('規則事件（空封包）', '與違例同構'),
}


def main():
    d = json.load(open(os.path.join(HERE, 'spec_fields.json')))
    relay = json.load(open(os.path.join(HERE, 'relay_ops.json')))
    remap = relay['remap']

    out = {}
    for op in sorted(set(CONFIRMED) | set(BY_SHAPE) |
                     {o for o in d if o.startswith('66')}, key=int):
        e = d.get(op) or {}
        s2c = e.get('s2c') or {}
        fields = [t for t, _ in s2c['variants'][0]['fields']] if s2c else []
        ent = {
            'fields': fields,
            'handler': s2c.get('handler'),
            'c2s_side': op in relay['relay'] and str(op) not in remap,
            'remapped_to': remap.get(op),
        }
        if op in CONFIRMED:
            ent.update(CONFIRMED[op])
            ent['confidence'] = 'high（有字串證據）'
        elif op in BY_SHAPE:
            ent['name'], ent['evidence'] = BY_SHAPE[op]
            ent['confidence'] = 'medium（同構推論，無字串）'
        else:
            ent['name'] = '（未分類的 66xx）'
            ent['confidence'] = 'low'
        out[op] = ent

    json.dump(out, open(os.path.join(HERE, 'rules_ops.json'), 'w'),
              indent=1, ensure_ascii=False, sort_keys=True)

    hi = [o for o in out if out[o]['confidence'].startswith('high')]
    md = [o for o in out if out[o]['confidence'].startswith('medium')]
    print(f'整理 {len(out)} 個 66xx/規則相關 opcode')
    print(f'  有字串證據（確定）: {len(hi)} → {sorted(hi, key=int)}')
    print(f'  同構推論（中等）  : {len(md)} → {sorted(md, key=int)}')
    print()
    for op in sorted(hi, key=int):
        print(f'  {op:>6} {out[op]["name"]}')


if __name__ == '__main__':
    main()
