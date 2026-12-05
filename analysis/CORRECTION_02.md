# ⚠️ 重要更正：`sub_C6E650` / `sub_C72940` 的真正語意

> 這份文件更正先前分析中的一個**重大誤解**。
> 我原本把 `sub_C6E650(32118, 6073, v3, v2)` 解讀成「(session=32118, id=6073, a, b)」，
> **這是錯的**。經 unicorn 執行真實機器碼驗證後，正確語意如下。

---

## 1. `sub_C72940` 直接構建「編碼器層」的封包，不是 composer

反編譯碼（0x00C72940）：

```c
int __thiscall sub_C72940(int this, __int16 Src, __int16 a3, int a4, int a5)
{
    v12 = 18;
    v8 = (char *)operator new[](0x12u);       // 18 bytes
    memset(v8, 0, 0x12u);
    *((_WORD *)v8 + 2) = Src;                 // v8[4..5]
    *((_WORD *)v8 + 3) = 10;                  // v8[6..7]   ★ 常數 10
    *((_WORD *)v8 + 4) = a3;                  // v8[8..9]
    *(_DWORD *)(v8 + 10) = a4;                // v8[10..13]
    *(_DWORD *)(v8 + 14) = a5;                // v8[14..17]
    sub_C78BA0(this + 32860, v8, v12);        // EncodePacket
    // 然後 WSASend
}
```

**實測**（unicorn，截取 `sub_C78BA0` 呼叫前的緩衝區內容）：

| 呼叫 | pre-encode 18 bytes |
|---|---|
| `sub_C72940(cli, 6073, 10, 0x11223344, 0xDEADBEEF)` | `00 00 00 00 b9 17 0a 00 0a 00 44 33 22 11 ef be ad de` |
| `sub_C72940(cli, 10, 10, 0, 0)` | `00 00 00 00 0a 00 0a 00 0a 00 00 00 00 00 00 00 00 00` |
| `sub_C72940(cli, 11, 16, 0x01020304, 0x05060708)` | `00 00 00 00 0b 00 0a 00 10 00 04 03 02 01 08 07 06 05` |

**⇒ 佈局：**

```
[0..3]   = 0                      （EncodePacket 會整個覆寫成亂碼標頭）
[4..5]   = Src  (u16)             → EncodePacket 當成 "封包編號 num"
[6..7]   = 10   (u16 常數)        → EncodePacket 當成 "長度 len"
[8..9]   = a3   (u16)             → payload 前 2 bytes
[10..13] = a4   (u32 LE)          → payload 中 4 bytes
[14..17] = a5   (u32 LE)          → payload 後 4 bytes
```

**⇒ 線路上的 payload（8-byte coder 標頭之後）固定是 10 bytes：**
```
u16 a3, u32 a4, u32 a5
```

而且**第一層的 `num` 欄位就是 `Src` 參數**，`len` 欄位固定是 **10**。

---

## 2. `sub_C6E650` 的參數對應

```c
int __cdecl sub_C6E650(__int16 a1, __int16 a2, int a3, int a4)
{
    return sub_C72940(dword_11FAA60, /*Src=*/a1, /*a3=*/a2, /*a4=*/a3, /*a5=*/a4);
}
```

所以：

```
sub_C6E650( PACKET_NUM , FIELD16 , DWORD_A , DWORD_B )
```

**不是** `(session, id, a, b)`。我先前把 `32118` 當成 session id、`6073` 當成封包 id，
兩者都錯了。實際上：

- **`32118` 是封包編號**（第一層 coder 的 `num`）
- **`6073` 是 payload 的第一個 16-bit 欄位**

### 2.1 為什麼所有 949 個呼叫都用 `32118`？

因為 **`32118` 是「業務封包」這個第一層編號**。TCP 連線上的第一層 `num` 只有少數幾個值：

| 第一層 num | 意義 | 證據 |
|---|---|---|
| 10 | 連線請求 | `sub_C72AF0(cli, 10, 0, ...)` |
| 11 | 金鑰交換 | `ProcessCoderPacket` 只接受 `num == 11` |
| 12 | 金鑰確認 | `sub_C72AF0(cli, 12, 0, ...)` |
| **32118** | **一般業務封包**（所有遊戲邏輯都走這裡） | 949 個呼叫點 |

換句話說：**真正的「封包 ID」在 payload 的第一個 u16 裡**，
而第一層的 `num` 只是「通道分類」。

這也解釋了為什麼客戶端收到的分派（`sub_A25300` 等）用的是
**5-byte 遊戲標頭的 ID**——那是 payload 的第一個 u16，不是第一層的 `num`。

---

## 3. 對伺服器的影響（極重要）

### 送給客戶端時（S→C）

先前這裡列了「(A) 10-byte 風格 / (B) Composer 風格」兩個選項並要求先確認分派依據。
現在不需要了：因為 (A) 那個 API 根本不會被呼叫，**實際只有 (B) 一種格式**。

### 客戶端實際送出的封包（C→S）

實際走的 API 是 `sub_C6E600(id, len, data)`：

- 5-byte 遊戲標頭 `[0]=checksum, [1..2]=封包 ID, [3..4]=payload 長度`
- payload = 呼叫者自組的 `data[0..len)`
- **沒有外層 num**

伺服器只要 `srv_decode()` 解出第一層 8-byte 框架，之後就是第 2 章描述的遊戲層，
不需要任何「剝掉前 2 bytes」的動作。

**⇒ 修正後的結論：這不是「雙重 ID」架構，`sub_C6E650` 是死碼。**

`sub_C72940` / `sub_C6E650` 確實會產生「外層 num + 內層 u16 ID」的 18-byte 框架，
但**這個 API 從未被執行過**：949 個呼叫點全部被 `if (錯誤碼 != 0)` 包住，
而那個錯誤碼變數被編譯器優化成常數 0，分支恆假。

證據（典型呼叫點 `sub_44C5E0`）：

```c
v9 = 0;                                     // 錯誤碼，編譯器優化成 0
v10 = sub_C6E600(6357, (char *)&v8 - (char *)&v7, &v7);
if ( v9 != 0 )                              // ← 恆假
    sub_C6E650(32118, 6357, v10, v9);       // ← 死碼
```

同一函式內 `sub_C6E600` 在同一行被正常呼叫且結果被使用 →
**`sub_C6E600(id, len, data)` 才是實際的送包 API**（946 個呼叫點）。

`sub_C6E600` 的語意已用 unicorn 直呼 `sub_C72AF0` 驗證（`analysis/verify_send_api.py`）：
5-byte 標頭的 `[1..2]` 就是封包 ID，payload 就是呼叫者給的 `data[0..len)`，**沒有外層 num**。

以下 §3 的逆向過程仍然有效（它證明了 `sub_C72940` 的內部行為），
但**不要把它當作實際線路格式**。線路格式見第 2 章。

---

## 4. 客戶端接收端的分派依據（★ 已解答）

`sub_A28000`（封包泵）的 `v12 == 6` 分支：

```c
sub_C6EF10(v9, a4);              // decomposer 驗證 5-byte 標頭 + checksum
v10 = sub_C6EFF0(v9);            // 讀 *(u16*)(buf+5) → 就是 5-byte 標頭的 [1..2]
(*(*(this)+252))(this, v10, pkt, len);   // → sub_A25300(this, id, pkt, len)
```

⇒ **分派依據是 5-byte 遊戲標頭裡的 ID，與第一層 8-byte 框架的 num 無關。**
（第一層框架的 num 只是 CTCPPacketCoder 的通道編號，客戶端在
`v12 == 7` 分支會把它當 `v8` 再轉發，屬 P2P 旁路。）

而送端走的是 `sub_C6E600` → `sub_C72AF0`，它寫出的緩衝區
`[0]=checksum [1..2]=id [3..4]=len [5..]=payload` 正好就是收端 `sub_C6EF10` 期望的格式。

**⇒ 前後完全對稱，沒有「轉換層」這回事。**
之前的困惑來自把死碼路徑（`sub_C6E650` 的 10-byte payload）當成實際格式。

---

## 5. 結論

| 項目 | 結果 |
|---|---|
| 實際送包 API | `sub_C6E600(id, len, data)`，946 個呼叫點 |
| 線路遊戲層 | 5-byte 標頭 + `data[0..len)` |
| 封包 ID 數量 | 410 個有 raw blob 呼叫；102 個另用 composer（有型別欄位） |
| `sub_C6E650` | 死碼（`if(err)` 恆假），949 個呼叫點 |
| 第一層 num 32118 | 與遊戲封包 ID 無關，是 coder 通道常數 |
| 分派依據 | 5-byte 標頭的 `[1..2]` |



原始的四個待確認問題，答案如下：

1. `sub_AEEFE0` 的 `Src` = composer 緩衝區（含 5-byte 標頭）或 `sub_C6E600` 的呼叫者緩衝區（同格式）→ **兩者一致**
2. TCP 接收端的 `sub_C6EF10(Src, a4)`，`Src` 來自 coder 解碼後的 payload → 就是送端寫出的同一塊位元組
3. **不需要轉換層**（前提錯誤：以為送端是 10-byte raw）
4. 已無需尋找

**已作廢的假設**：先前認為「客戶端用 sub_C6E650 送出雙重 ID 封包」——
這個 API 是死碼，實際不存在於線路上。
