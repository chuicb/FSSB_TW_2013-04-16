# 出手相同，不表示抄到；同一個名字，也可能沒有 StealIn

[主動抄截](../steal.md) · [掉球與爭搶](../pickup.md) · [移動與碰撞](../movement.md) · [能力與技能](../gameplay.md)

## 十二碼對，十個名字

`43E550` 組減 1 查 `4444A8`，21 從號減 1 查 `445644`，22 直接比三個號。`steal-motion` 的 applyOutput 指[這幾條回應](steal-apply.md)能寫的現號，並非全遊戲可達性。4 被寫成 5；7、8 不在本次提案。

| 組號 | 43E550 內 | 名 | M、F 幀數 | M 事件／約幀位 | F 差異 |
| --- | --- | --- | --- | --- | --- |
| 21:1 | 443836 | N_STEAL_RIGHT_1 | 17、17 | SnSteal／3、SnCatch／7、SnTouch／7、StealIn／7 | 同 |
| 21:2 | 443836 | N_STEAL_RIGHT_1 | 17、17 | SnSteal／3、SnCatch／7、SnTouch／7、StealIn／7 | 同 |
| 21:3 | 443845 | N_STAND_3SECOND_STEAL_1 | 61、61 | StealIn／45 | 同 |
| 21:4 | 443854 | N_STAND_3SECOND_STEAL_2 | 36、36 | StealIn／35 | 無 |
| 21:5 | 443854 | N_STAND_3SECOND_STEAL_2 | 36、36 | StealIn／35 | 無 |
| 21:6 | 443863 | N_STEAL_LEFT_1 | 14、14 | SnSteal／2、SnCatch／5、SnTouch／5、StealIn／5 | 同 |
| 21:7 | 443872 | N_BACKDOWN_STEAL_LEFT_1 | 37、37 | 無 | 同 |
| 21:8 | 443881 | N_BACKDOWN_STEAL_LEFT_2 | 21、21 | 無 | 同 |
| 21:9 | 443890 | N_STAND_3SECOND_STEAL_3 | 21、21 | SnSkid／4、SnTouch／6、StealIn／6 | 同 |
| 22:1 | 4438C8 | B_STEAL_1 | 24、24 | SnHoldback／1、SnSkid／10 | SnHoldback／1、SnSkid／9 |
| 22:2 | 4438D7 | B_STAND_3SECOND_STEAL_1 | 81、81 | 無 | 同 |
| 22:3 | 4438E6 | B_STEAL_2 | 26、26 | SnHoldback／7、SnJump／8、SnLanding／20 | 同 |

M、F 是兩份 SAP 名單；以各一個同名群組、零延遲的[查名方式](timelines.md)試取。Sn 開頭的是[聲音線索](steal-sounds.md)，表中「無」是不含標記，片尾不是必須寫在段裡的事件。不能只以幀位除以 30 推程式時點，另有[倍率](steal-history.md)、過渡與離散步序。

## 同名多段

沿[預覽](previews.md)同一個 `active` 函式，取最後一筆精確同名；原始列全留在 `steal-clips`。下表只比較三項，不能反推全部軌道逐位相同。

| 組號 | 表 | 依序候選，最後一段為本表採用者 | 幀數、率和事件相同 |
| --- | --- | --- | --- |
| 21:9 | M | sap2/c_common_3.sap#112、sap3/c_common_3.sap#2 | 是 |
| 21:9 | F | sap_f2/c_female_1.sap#240、sap_f3/c_female_1.sap#2 | 是 |
| 22:3 | M | sap2/c_common_3.sap#111、sap3/c_common_3.sap#1 | 是 |
| 22:3 | F | sap_f2/c_female_1.sap#239、sap_f3/c_female_1.sap#1 | 是 |

1、2 同段；4、5 也同段。**4/5 的 M 有 StealIn，但 F 無**，兩者都是 36 幀；22:1 的 `SnSkid` 相差約一幀。`steal-atoms` 不合併同一幀的事件。另看[取樣](steal-track.md)與[時序](steal-notices.md)。
