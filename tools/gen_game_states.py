#!/usr/bin/env python3
"""對戰狀態機 `dword_11B6084` → `tools/game_states.json`

## 怎麼找到的

6705（`sub_A48180`）的字串 `"Game didn't started yet."` 旁邊寫著：

    dword_11B6084 = 4;

而 6702（`sub_A481F0`）的 `"State Wrong: %d"` 印的正是這個變數：

    if ( dword_11B6084 != 1 )
        ("...", "State Wrong: %d", dword_11B6084);

所以 `dword_11B6084` 就是對戰狀態機的狀態值。掃過全部 41 個賦值點，
得到 14 個狀態值 {0,1,2,4,5,6,7,8,9,11,12,13,14,15}（沒有 3、10）。

## 每個狀態的證據

- `case` 標籤本身（`switch (dword_11B6084)` 在 sub_A48EB0 行 757712）
- 進出該狀態時呼叫的函式
- 進入時設定的 `*(this+204)`（計時／倒數秒數）與 `flt_11B6088`
- 每個狀態對應的計時器欄位各自獨立（`+236` 累加、`+220` 子狀態）

## 注意

狀態值是**執行期**的遊戲狀態，不是封包欄位。它會經由 6708 的 `state`
欄位傳出去（6708 前段 `u8 state, u8 prevState`），所以伺服器若要重播/
模擬對戰，需要知道這套狀態。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

STATES = {
    '0': {
        'name': 'IDLE / 未初始化',
        'note': 'sub_A45B60 設定；比賽尚未進入流程',
        'evidence': '行 756300',
    },
    '1': {
        'name': 'READY / 就緒待開球',
        'note': '6702 要求「狀態必須是 1」才會計分；6705 說「還沒開始」時設 4',
        'evidence': '"State Wrong: %d" 的守門條件 dword_11B6084 == 1（行 757268）',
    },
    '2': {
        'name': 'PLAYING / 比賽進行中',
        'note': '主計時器 flt_11B6088 每秒遞減；*(this+236) 累加超過 1.0 就扣 1 秒',
        'evidence': 'case 2（行 757725）：flt_11B6088 -= 1.0；*(this+220)==8 時呼叫 sub_A47740',
    },
    '4': {
        'name': 'NOT_STARTED / 比賽還沒開始',
        'note': '6705 收到空封包且 *(this+233)==0 時設這個值，並印 "Game didn\'t started yet."',
        'evidence': 'sub_A48180 行 757238；6702 的 "State Wrong" 分支也設 4',
    },
    '5': {
        'name': 'PAUSED / 暫停或中場',
        'note': '多處 `dword_11B6084 == 5` 的守門（行 756359/756366/758591/760434/762682）',
        'evidence': 'sub_A481F0 行 757315、sub_A580D0、sub_A58460、sub_A59950',
    },
    '6': {
        'name': 'ROUND_END / 單回合結束',
        'note': 'case 6 設回 1 並呼叫 sub_A47220（= 6602 call_start 的送出端）',
        'evidence': 'case 6：dword_11B6084 = 1; sub_A47220(this)',
    },
    '7': {
        'name': 'SHOT / 投籃動作中',
        'note': 'case 7 與 8/9/10/15 共用分支',
        'evidence': 'sub_A4A9B0 行 758318；sub_A57C60 行 763134',
    },
    '8': {
        'name': 'SCORE / 得分判定',
        'note': '6703 進入前有 `dword_11B6084 != 8` 的檢查（行 757355）',
        'evidence': 'sub_A485D0 行 757360',
    },
    '9': {
        'name': 'SHOT_RESULT / 投籃結果',
        'note': '與 7/8/10/15 同組',
        'evidence': 'sub_A4A9B0 行 758339',
    },
    '11': {
        'name': 'REPLAY / 重播',
        'note': 'case 11 呼叫 sub_A4B220；進入時設 flt_11B6088',
        'evidence': 'sub_A57C60 行 763161；sub_A59150 行 763722/763727',
    },
    '12': {
        'name': 'REPLAY_END / 重播結束',
        'note': 'case 12 設回 2（PLAYING）並呼叫 sub_A468A0(this, 5)',
        'evidence': 'sub_A57C60 行 763166；sub_A59150 行 763711/763738',
    },
    '13': {
        'name': 'COUNTDOWN / 倒數（開球或發球前）',
        'note': 'flt_11B6088 遞減到 0 就轉 14；進入時 *(this+204)=10 或 5',
        'evidence': 'case 13（行 757714）：flt_11B6088 <= 0 → 14，*(this+204)=3.0',
    },
    '14': {
        'name': 'BUZZER / 哨音／死球',
        'note': '從 13 遞減歸零後進入，設 *(this+204)=3 並呼叫 sub_A48B00(1)/sub_A47E60',
        'evidence': 'case 13 的分支；sub_A48EB0 行 757719',
    },
    '15': {
        'name': 'RESET / 重置',
        'note': '與 7/8/9/10 同組',
        'evidence': 'sub_A4A9B0 行 758267',
    },
}

TRANSITIONS = {
    '13->14': '倒數歸零（flt_11B6088 <= 0）→ 哨音，*(this+204)=3.0',
    '2->13': '*(this+219) != 0（得分／死球）→ 進倒數，flt_11B6088=19.0',
    '4->1': 'case 4 → 設 1，呼叫 sub_A47220（送出 6602 call_start）',
    '6->1': 'case 6 → 設 1，呼叫 sub_A47220（送出 6602 call_start）',
    '5->2': 'case 5 → 設 2，sub_A468A0(this, 6)',
    '12->2': 'case 12 → 設 2，sub_A468A0(this, 5)',
    '8/9/10->2': 'case 8/9/10 → 設 2，sub_A46110 + sub_A468A0(this, 7)',
    '224flag->1': '*(this+224)!=0 且 (*(v26+4740) & 1) → 設 1',
    '224flag->4': '*(this+224)!=0 且 (*(v90+12) & 0x10) → 設 4（中止）',
    '224flag->2': '*(this+224)!=0 其他情況 → 設 2，記錄 flt_11B6088',
}


def main():
    json.dump({'states': STATES, 'transitions': TRANSITIONS,
               'variable': 'dword_11B6084',
               'switch_at': 'sub_A48EB0 (00A48EB0) 行 757712',
               'observed_values': sorted(STATES, key=int)},
              open(os.path.join(HERE, 'game_states.json'), 'w'),
              indent=1, ensure_ascii=False, sort_keys=True)
    print(f'對戰狀態機：{len(STATES)} 個狀態、{len(TRANSITIONS)} 條轉移')
    print(f'  狀態值: {sorted(STATES, key=int)}')
    print(f'  缺席值: 3, 10（程式中沒有賦值）')
    print()
    for k in sorted(STATES, key=int):
        print(f'  {k:>2} {STATES[k]["name"]}')


if __name__ == '__main__':
    main()
