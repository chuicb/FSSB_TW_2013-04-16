# 從選角進創角｜三個不同的條件來源

[創角指南](../creation.md) · [選角與 6100](creation-roster.md) · [槽位按鈕](creation-menu.md) · [網咖頁](creation-pc.md) · [一般頁](creation-normal.md)

這裡把 Channel 記作 C、由 v23 取得的共用物件記作 G、PopupCreate 記作 P。三者 +位移都是十進位 byte；不要把 G 當下面的絕對位址。

## 進畫面前後的寫點

- Common `8498 → 5EEDF0`：首個整數給 G+3888，另五個給 +3892 起（有管理物件才寫）。點建立比 **+3896**，點欄位比 **+3892**，都要恰等 1。未過時另見 G+3888 % 100 == 2 才取 `T_MSG_MENTOR_001`。
- Common `5203 → 5F4CC0`：七個整數中的前 3 個分別等於 1 時寫 G+6697/6698/6699 = 1；這三支不是用 0 覆寫。
- Channel `6135 → 61E530`：四個整數依序給 C+252、C+240、暫存、C+332。第三個值再寫 G+6692。`61E657/667/677` 三個有號門檻依序置 C+277/278/279，再複製到 G+6688/6689/6690；另依 C+240 > 0 對建立鍵呼 +32(1 或 0)。
- C+277…279 在 `6125F0` 設頁可清零。**只看這次處理**，已置 1 的格不因輸入變小就歸零。這跟結果 −6 顯示的 Lv16 文字不是同一筆證據。

| 6135 第三欄例 | 從 000 起 | 從 110 起 |
| --- | --- | --- |
| 0 | 000 | 110 |
| 15 | 000 | 110 |
| 16 | 100 | 110 |
| 26 | 100 | 110 |
| 27 | 110 | 110 |
| 40 | 110 | 110 |
| 41 | 111 | 111 |
| 42 | 111 | 111 |

## 直接建立與詢問欄位，按鈕不同

C.v10 `61B360`。`button_create_character` 還要 C+240 ≥ 1。沿 C+6124…6128 的向量，每列 396 B；以 **1 起算**比 C+248，取命中列 +204。值 2 → C+324 設 1；3 → 設 5；未中或別值這裡不寫。
把 C+324 的 4 B 給 8 命令 2，再給 8 命令 1、加 2 B 零後把 6 B 給 8 和 9 命令 3（`61B5BA–61B69B`）。這是同一塊緩衝的兩種讀法；不是先開 30。

以下按**程式比較順序**對 `ui_channel/ui_channel.bml` 的子號，省 button_；星號比前綴，空白用 –。欄位路徑另設 C+324=2，列 `623E10`（6205）短值。只列所在分支，不由此預測回覆。

| 比較 VA | ID | 子號 | 比 G+ | 6205 分支值或另路 |
| --- | --- | --- | --- | --- |
| 61B399 | create_character | 10 | 3896 | 工廠 8 |
| 61B9F4 | buy_slot | 16 | 3892 | 0 |
| 61BAEB | buy_slot_wondergirls | – | 3892 | 2 |
| 61BB02 | buy_slot_wondergirls_icon_* | – | 3892 | 2 |
| 61BBF9 | buy_slot_special | 61 | 3892 | 1 |
| 61BC0E | buy_slot_special2 | 62 | 3892 | 1 |
| 61BC23 | buy_slot_special3 | – | 3892 | 1 |
| 61BC3A | buy_slot_special_icon_* | – | 3892 | 1 |
| 61BD31 | buy_slot_kbl | – | 3892 | 3,4 |
| 61BD48 | buy_slot_kbl_icon_* | – | 3892 | 3,4 |
| 61BE4C | buy_slot_kara | 63 | 3892 | 5 |
| 61BE63 | buy_slot_kara_icon_* | 64,65,66,67,68 | 3892 | 5 |
| 61BE7A | buy_slot_wondergirls_icon_* | – | 3892 | 前臂已比 |
| 61BF71 | buy_slot_fx | – | 3892 | 7 |
| 61BF94 | buy_slot_fx_icon_* | – | 3892 | 7 |
| 61C08B | buy_slot_mudo | 52 | 3892 | 8 |
| 61C0AE | buy_slot_mudo_icon_* | 53,54,55,56,57,58 | 3892 | 8 |
| 61C1A5 | buy_slot_4minute | – | 3892 | 10 |
| 61C1C8 | buy_slot_4minute_icon_* | – | 3892 | 10 |
| 61D4DD | avatarsupply | 44 | 3892 | 6 |
| 61D5D4 | specialavatarsupply | – | 3896 | 工廠 19 回命令 45 |

- KBL 同支先後 3、4；Wondergirls 前綴在 KARA 又比一次，但前面已先處理。反過來，#69…76 的 `button_buy_slot_Tara` 與七個 `tara_icon_` 在這批比較無對應。
- `button_specialavatarsupply` 有比較、此面板沒鍵。它在條件成立時經 19 登記回 45；`618C30` L360641–360646 讀首 byte 非零才呼 `61B150`（8317）。[8318 的 31 頁](creation-menu.md) 另有收點，不由號碼相鄰推配對。

## 6206 首個有號短值才決定 P+1128

`617436 → 621840`。先排程關 30，再按下表寫 P+1128；未列的值**沒有這個寫入**，後面仍排程開 30、給命令 0。若 C+240 > 0 另給 2。`79BCA0` 入口先設 P+188=1，命令 2 又清成 0。

| 首值 | 比較 VA | 模式 | 寫 VA | 795440 子面板 | 本包 |
| --- | --- | --- | --- | --- | --- |
| 0 | 6218D8 | 1 | 6218DF | ui_createchar_normal/ui_popup_normal.bml | 有 |
| 1 | 6218F2 | 10 | 6218FA | ui_createchar_normal/ui_popup_special.bml | 有 |
| 2 | 62190D | 2 | 621915 | ui_createchar_add/ui_popup_charadd_wondergirls.bml | 有 |
| 3 | 621928 | 3 | 621939 | ui_createchar_kbl/ui_popup_charadd_kbl.bml | 未見 |
| 4 | 621931 | 3 | 621939 | ui_createchar_kbl/ui_popup_charadd_kbl.bml | 未見 |
| 6 | 62194C | 5 | 621954 | ui_createchar_event/ui_popup_charadd_event.bml | 有 |
| 7 | 621964 | 6 | 62196C | ui_createchar_fx/ui_popup_charadd_fx.bml | 未見 |
| 8 | 62197C | 7 | 621984 | ui_createchar_mudo/ui_popup_charadd_mudo.bml | 未見 |
| 9 | 621994 | 8 | 62199C | ui_createchar_tara/ui_popup_charadd_tara.bml | 未見 |
| 10 | 6219AC | 9 | 6219B4 | ui_createchar_4minute/ui_popup_charadd_4minute.bml | 未見 |
| 12 | 6219C4 | 12 | 6219CC | ui_createchar_snsd/ui_popup_charadd_snsd.bml | 未見 |

**例：5 不是模式 4 的證據。** 6205 有值 5 的實體呼叫，6206 這段卻不測 5，也不寫模式 4。另有測 9、12，不表示本頁就有相應送點。

## 初始化函式能告訴我們什麼

`106DC00` 有 `105CE60` 指標，後者以 `11B67F0` 為 this 呼 `AE8E10`；`445880` 也回這個基址。逐筆保留這段直線程式對所選 DWORD 的寫入，不能只看第一次清零，也不將最後一次當成玩家點擊時的記憶體。

| 位址 | 偏移 | 依次寫入 VA:值 | 比較 VA |
| --- | --- | --- | --- |
| 11B6888 | 152 | AE8F9D:0 | 795A4C |
| 11B69C8 | 472 | AE93AD:0,AE9A90:1 | 661046 |
| 11B6A0C | 540 | AE9449:0,AE9A4F:1 | 6632DC |
| 11B6A10 | 544 | AE9456:0,AE9B05:1 | 663652,6637CE |
| 11B6A00 | 528 | AE9422:0,AE9A28:1 | 57C7B3,57DA21 |
| 11B67F0 | 0 | AE8E1A:0,AE97D0:1 | 57C94A,57DAFD |
| 11B69AC | 444 | AE9352:0 | 57D5BD |
| 11B6A50 | 608 | AE9519:0 | 57D7B4 |
| 11B69C0 | 464 | AE9393:0 | 57E870 |
| 11B6A4C | 604 | AE950C:0 | 57EA67 |
| 11B6A54 | 612 | AE9526:0 | 57EC5E |

- **若只沿用這些末值**：模式 1 走 `11B6888=0` 的 L525174–525253。看 P+224 起四個價格，−1 隱對應圖示底，索引 3 另隱第二額外鍵等；非 −1 的臂再看 P+188，零對兩個基本鍵呼 +32(0)，非零對第一鍵呼 +32(1)。不是另一臂的 G+6697/6688 測試。
- 同一假設：`11B69C8=1`，一般第二頁 L392193–392204 對位置左右鍵各呼 +32(0)、+36(0)。膚色上下界 0…7 → `0,1,2,3,4,6,8,7`。`11B6A00=1` 則 [動作載入](creation-preview.md) 看清單臂。
- 這不是帳號或營運設定快照。以上不證明能按、可購或可建立，亦未執行客戶端。

`create-gates.tsv`、`create-channel.tsv`、`create-popup.tsv`、`create-init.tsv`。
