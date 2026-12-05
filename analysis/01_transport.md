# FreeStyle 街頭籃球 (TW 2013-04-16) — Packet 完全解析文件
## 第 1 章：TCP 傳輸層（雙層加密、握手、金鑰排程）

> **驗證等級說明**
> - ★★★ = 以 unicorn 直接執行原 exe 機器碼交叉驗證（雙向 600/600 封包一致）
> - ★★ = 反編譯碼原文確認（函式全文可證）
> - ★ = 由呼叫樣式推定（尚未執行驗證）
>
> 本章所有內容均為 ★★★，工具鏈：`analysis/emu.py`（unicorn 執行真實機器碼）
> + `analysis/tcp_coder.py`（Python 重實作）。驗證腳本：`analysis/verify_coder.py`。

---

### 1.1 為何是「雙層」

```
┌──────────────────────────────────────────────────────────────┐
│  應用層（遊戲封包）                                            │
│  Composer 產生 payload → 封包 ID + payload                    │
├──────────────────────────────────────────────────────────────┤
│  CTCPPacketCoder   ← 第 2 層：8 byte 混淆標頭 + 主體 XOR        │
│  出向 sub_C78BA0 (Encode)     入向 sub_C78740 (Decode)         │
│  長度查詢 sub_C78660 (GetPacketLen)                            │
├──────────────────────────────────────────────────────────────┤
│  CTCPClient  socket 環形緩衝區 0x8000 bytes                    │
│  sub_C71FA0 → recv → sub_C72330 → ProcessCoderPacket           │
├──────────────────────────────────────────────────────────────┤
│  TCP（Winsock2 / IOCTL FIONBIO 非阻塞）                        │
└──────────────────────────────────────────────────────────────┘
```

**重要觀念：Encode 與 Decode 不是互逆函式。** 兩者使用**完全不同的標頭排列**與
**不同的金鑰組**，各自有獨立的計數器與滾動狀態。這是本專案最大的陷阱；
若天真地假設「同一組金鑰雙向對稱」會 100% 失敗。

#### 出向（Client→Server，由 `sub_C78BA0` 產生）

8-byte 標頭實測佈局（`num=0xABCD, len=2, skey=0x11223344, ckey=0x55667788`）：

```
cd ba 44 4c 77 44 dc 75
│  │  │  │  │  │  │  └── B7 = len_lo ^ K2
│  │  │  │  │  │  └───── B6 = num_hi ^ K2
│  │  │  │  │  └──────── B5 = T3
│  │  │  │  └─────────── B4 = len_hi ^ K2
│  │  │  └────────────── B3 = T1
│  │  └───────────────── B2 = T2
│  └──────────────────── B1 = num_lo ^ K2
└─────────────────────── B0 = T0
```

| 欄位 | 位置 | 遮罩 |
|---|---|---|
| tag `T` | `B0=T0, B3=T1, B2=T2, B5=T3` → `T = B0 \| B3<<8 \| B2<<16 \| B5<<24` | — |
| num | `lo@B1, hi@B6` → `num = (B1 \| B6<<8) ^ word[+0x5E]` | `word[+0x5E]` |
| len | `lo@B7, hi@B4` → `len = (B7 \| B4<<8) ^ word[+0x5E]` | `word[+0x5E]` |
| tag 值 | `T = [+0x54] ^ ( ++[+0x8C] )` | — |
| 主體 | 8 之後全部，XOR `dword[+0x68]` | — |
| 尾端 | rem 1/2/3 → `byte[+0x5C]` / `word[+0x5E]` / `word[+0x5E]`+`byte[+0x64]` | — |

#### 入向（Server→Client，由 `sub_C78740` 解出）

| 欄位 | 位置 | 遮罩 |
|---|---|---|
| tag `T` | `B3=T0, B7=T1, B1=T2, B5=T3` → `T = B3 \| B7<<8 \| B1<<16 \| B5<<24` | — |
| num | `hi@B0, lo@B6` → `num = (B0<<8 \| B6) ^ word[+0x76]` | `word[+0x76]` |
| len | `lo@B2, hi@B4` → `len = (B2 \| B4<<8) ^ word[+0x76]` | `word[+0x76]` |
| tag 檢查 | `++[+0x90] == [+0x54] ^ T`（否則斷線） | — |
| 主體 | 8 之後，XOR `dword[+0x84]` | — |
| 尾端 | rem 1/2/3 → `byte[+0x74]` / `word[+0x76]` / `word[+0x76]`+`byte[+0x78]` | — |

`X = [+0x54] = skey ^ ckey`

> **注意兩點不對稱**：
> 1. **tag 位置不同**：出向 `(B0,B3,B2,B5)`，入向 `(B3,B7,B1,B5)`。
> 2. **num 高低位相反**：出向 `lo@B1, hi@B6`，入向 `hi@B0, lo@B6`。
>
> 若把出向的封包解析器直接拿來解析入向，num 會是 byte-swap 的結果，
> 而長度會讀到 tag 的位元組——症狀是「看起來收到封包，但 ID 全錯」。

---

### 1.2 握手流程（★★★）

TCP 連線建立後，由 CTCPClient 的狀態機處理：

```
Client ──── #10 (0 bytes) ───────────────▶ Server      連線請求
Client ◀─── #11 (>=16 bytes) ────────────  Server      金鑰交換
Client ──── #12 (0 bytes) ───────────────▶ Server      確認，之後全部走編碼封包
```

**#11 的內容佈局**（`ProcessCoderPacket`, 0x00C72F40）：

```c
if ( usPacketLen < 16u || usPacketNum != 11 )  return 0;   // 只認 num==11 且 >=16 bytes
v9 = *(_DWORD *)(a4 + 3);     // 讀「尚未解密」的 payload（偏移 3，非對齊）
v6 = *(_DWORD *)(a4 + 7);     // 偏移 7
sub_5C8D60(&v8, &v7);         // v8 = 1161474809 (0x4538A4F9),  v7 = 394193426 (0x177F4ED2)
v9 ^= v8;                     // skey = dword@+3 ^ 0x4538A4F9
CTCPPacketCoder::InitializeInstance(this + 32860, v9, v7 ^ v6);
//                                              ^skey   ^ckey = dword@+7 ^ 0x177F4ED2
streambuf::unbuffered(this + 32860, 1);        // ★ 設 [+8]=1 → 進入「有框架」模式
sub_C72AF0(this, 12, 0, nullptr, nullptr);     // 送出 #12
SetOwningNode(this + 32860, (void*)1);         // ★ 設 [+4]=1 → 允許編碼
```

所以 **Server 在握手時必須產生兩把 32-bit 金鑰**，放進 #11 的 payload：

```
payload[0..2]  = 任意（不參與）
payload[3..6]  = skey ^ 0x4538A4F9     (小端)
payload[7..10] = ckey ^ 0x177F4ED2     (小端)
payload[11..15]= 任意（≥16 bytes 即可，建議填 0）
```

> 注意：`#11` 本身是**未編碼**的封包（此時 coder 尚未初始化），
> 但 `#11` 仍走 8-byte 的「長度框架」——見 §1.4。

---

### 1.3 金鑰初始化完整推導（★★★ 執行驗證）

`CTCPPacketCoder::InitializeInstance(this, skey, ckey)` 0x00C73070：

**第一步：填入 61 個常數表**

```c
// 位移, 值   （全部 dword）
0x010:0x001A56DB  0x014:0x000E7593  0x01C:0x00087CEB  0x028:0x00000011
0x02C:0x00000000  0x030:0x000D89E3  0x040:0x00005B01  0x044:0x0000014B
0x058:0x000B4E57  0x060:0x00000000  0x06C:0x00036EB3  0x07C:0x0000C7E1
0x080:0x001E8479  0x088:0x0000018D  0x094:0x000004CD  0x098:0x001DA2C7
0x09C:0xFFFFFF80  0x0A4:0x00000019  0x0A8:0x0000007F  0x0AC:0xFFFFFF00
0x0B0:0x00000007  0x0B4:0x00009E5F  0x0B8:0x000E4777  0x0C0:0x00000099
0x0C4:0xFFFFF800  0x0C8:0x00000015  0x0CC:0x00000017  0x0D0:0x000007FF
0x0D8:0x0000000B  0x0E0:0x0000001F  0x0E8:0x00002419  0x0EC:0x00002333
0x0F0:0x0000007B  0x0F4:0x000000C6  0x100:0x00000008  0x104:0x00000018
0x108:0x000003FF  0x118:0x0000000B  0x11C:0x00000001  0x120:0x00000002
0x124:0x00000005  0x128:0x00000009  0x12C:0x00000011  0x130:0x0000001F
0x134:0x0000000B  0x138:0x00000015  0x13C:0x00000049  0x144:0x00000004
0x148:0x00000009  0x14C:0xFFFF0000  0x154:0x000000FF  0x158:0x00000003
0x160:0x00000007  0x164:0x00000002  0x168:0x00080C3B  0x16C:0x0000001B
0x170:0x00000005  0x174:0x000001E7  0x178:0x00000005
// 非 dword：
[+0xF8]=(byte)0x05  [+0xFA]=(word)0x0001  [+0xFC]=(byte)0x09
[+0x10C]=(byte)0x1F [+0x10E]=(word)0x000C  [+0x114]=(byte)0x03
[+0x180]=(byte)0x00
```

**第二步：`SetOwningNode(this,0)` → `[+4]=0`；`unbuffered(this,0)` → `[+8]=0`**
（握手完成後這兩個會被改成 1，見 §1.2）

**第三步：`sub_C73420(skey)`**

```c
[+0x3C] = skey;
[+0x18] = ROL32( ([+0x98] ^ [+0x3C]), [+0xA4] );     // 迴圈左移，移位量 = [+0xA4] = 25
// 反編譯：result = *(this+6) >> *(this+44);  *(this+6) = result | (*(this+6) << *(this+41));
// 即 eax = x>>25;  [+0x18] = eax | (x<<7)   → 等同 ROL(x,7) 或 ROR(x,25)
```

**第四步：`sub_C73480(ckey)` — 這一步產生所有實際金鑰**

```c
[+0x34] = ckey;
[+0x54] = X = skey ^ ckey;                        // ★ 標頭 tag 基準
[+0x8C] = X ^ 0xAAAAAAAA;                         // 出向 seed
[+0x90] = X ^ 0x55555555;                         // 入向 seed

// --- 出向金鑰（來自 [+0x8C]）---
[+0x5C] = (byte)( [+0x8C] >> [+0x124] );          // >>5   → byte
[+0x5E] = (word)( [+0x8C] >> [+0x128] );          // >>9   → word
[+0x64] = (byte)( [+0x8C] >> [+0x12C] );          // >>17  → byte
[+0x68] = ( ([+0x8C] << [+0x134]) | ([+0x34] >> [+0x138]) );
//          ( [+0x8C] << 11 ) | ( ckey >> 21 )

// --- 入向金鑰（來自 [+0x90]）---
[+0x74] = (byte)( [+0x90] >> [+0x158] );          // >>3   → byte
[+0x76] = (word)( [+0x90] >> [+0x160] );          // >>7   → word ★ 最重要
[+0x78] = (byte)( [+0x90] >> [+0x164] );          // >>2   → byte
[+0x84] = ( ([+0x90] << [+0x16C]) | ([+0x3C] >> [+0x170]) );
//          ( [+0x90] << 27 ) | ( skey >> 5 )

// --- 覆寫（注意順序，後者勝）---
[+0x90] = [+0x54] & 0xFFF;
[+0x8C] = [+0x90] ^ 0xCCC;
```

**第五步：兩個計數器歸零**

```c
[+0x88] = 0;   // 出向序號（sub_C78E90 用 ++[+0x8C]，但 [+0x8C] 已被覆寫）
[+0x94] = 0;   // 入向序號（sub_C78E50 用 ++[+0x90]）
```

**⚠️ 這裡有個必須正確理解的細節：**

`sub_C78E90` 實作的是 `v2 = *(this+35) + 1; *(this+35) = v2; *(this+0x24) = *(this+21) ^ v2;`
也就是 **`++[+0x8C]` 然後 `[+0x24] = [+0x54] ^ [+0x8C]`**。
而 `[+0x8C]` 在初始化最後被設成 `(X & 0xFFF) ^ 0xCCC`。
所以**第一包**的 tag = `X ^ ((X & 0xFFF) ^ 0xCCC ^ 1)`。

`sub_C78E50` 則是 `v3 = ++[+0x90]; return v3 == ([+0x54] ^ tag);`
`[+0x90]` 被設成 `X & 0xFFF`，所以**第一個被接受的入向 tag** = `X ^ ((X & 0xFFF) + 1)`。

**⇒ 伺服器端必須維護兩個獨立計數器：**

```
ctr_tx = (X & 0xFFF) ^ 0xCCC;   // 對應客戶端的「出向」→ 伺服器「入向」解碼
ctr_rx = (X & 0xFFF);           // 對應客戶端的「入向」→ 伺服器「出向」編碼
```

每次收送各 +1（32-bit 環繞）。

以 `skey=0x11223344, ckey=0x55667788` 為例（**由 unicorn 執行原機器碼取得的實測值**，可作為實作正確性的回歸測試向量）：

| 項目 | 值 |
|---|---|
| `X = skey ^ ckey` | `0x444444CC` |
| `[+0x8C]`（出向計數器 / seed） | `0x00000800`（= `(X & 0xFFF) ^ 0xCCC` = `0x4CC ^ 0xCCC`）|
| `[+0x90]`（入向計數器 / seed） | `0x000004CC`（= `X & 0xFFF`）|
| `[+0x18]`（ROL 中間值） | `0x06227F23` |
| 出向 K1 `[+0x5C]` | `0x73` |
| 出向 K2 `[+0x5E]` | `0x7777` |
| 出向 K3 `[+0x64]` | `0x77` |
| 出向 K4 `[+0x68]` | `0x777332AB` |
| 入向 r1 `[+0x74]` | `0x33` |
| 入向 r2 `[+0x76]` | `0x2223` |
| 入向 r3 `[+0x78]` | `0x66` |
| 入向 r4 `[+0x84]` | `0xC889119A` |

> 註：出向金鑰（`+0x5C..+0x68`）取自 `[+0x8C] = 0x800`，入向金鑰（`+0x74..+0x84`）
> 取自 `[+0x90] = 0x4CC`，所以兩側數值不同——這正是「Encode/Decode 不對稱」的根源。
> 其他 skey/ckey 組合請以 `analysis/tcp_coder.py` 的 `Coder().init_instance()` 計算。

---

### 1.4 8-byte 長度框架（兩種模式）

`[+8]` 是模式旗標：
- `[+8] == 0` → **裸模式（握手期）**：封包只有 `num(2) + payload`，長度由 recv 邊界決定
- `[+8] != 0` → **框架模式（遊戲期）**：8-byte 標頭，其中含 16-bit 長度

`sub_C78660` (GetPacketLen)：

```c
if ([+8] == 0) {
    lo = ring[(tail+6) & 0x7FFF];
    hi = ring[(tail+7) & 0x7FFF];
    return (lo | hi<<8) + 8;            // 回傳「總長度」
}
// 框架模式
lo = ring[(tail+2) & 0x7FFF];
hi = ring[(tail+4) & 0x7FFF];
len = word[+0x76] ^ (lo | hi<<8);
if (len > avail - 8)  return -1;        // 資料還沒收齊
return len + 8;                          // 總長度 = payload + 8
```

**⇒ 長度欄位在 `B[2]`(lo) 與 `B[4]`(hi)，遮罩 `word[+0x76]`，值為「payload 長度」（不含 8）。**

> ⚠️ **這兩個 byte 只在「入向」佈局裡是長度**。出向（Client→Server）的長度在
> `B[7]`(lo) / `B[4]`(hi)，而 `B[2]` 是 tag 的 T2。`GetPacketLen` 之所以能
> 用同一段程式碼讀兩邊，是因為**客戶端只用它讀入向封包**；
> 伺服器若要實作 C→S 的框架讀取，必須自己用 `B[7]/B[4]`。
> （實測：把出向封包餵給 `sub_C78660` 會回傳 ~64000 的荒謬長度。）

`DecodePacket` 由 `sub_C72330` 驅動，每次消耗一個完整框：

```c
// sub_C72330（節錄）
v11 = sub_C78660(this+32860, this+30, *(WORD*)(this+32798), *(WORD*)(this+32800));
if (v11 >= 0) {
    *a3 = v11;                                    // 回傳總長度
    memcpy(a4, this + tail + 38, *a3 - 8);        // 先把「已編碼主體」複製出去
    if (sub_C78740(this+32860, this+30, tail, a4, *a3 - 8, (int)a2) >= 0) {
        *(WORD*)(this+32798) += *a3;              // 推進 tail
        *(WORD*)(this+32800) -= *a3;              // 減少 avail
        *(WORD*)(this+32798) &= ~0x8000u;
        *a3 -= 8;                                 // 回傳 payload 長度
    }
}
```

> **⚠️ 關鍵陷阱：`sub_C78740` 對 `a4` 做**就地 XOR**，
> 而 `a4` 是呼叫者事先複製好的「已編碼主體」。
> 這代表原始碼看起來像 `*(_DWORD*)a4 ^= key`，其實是在解自己傳入的副本。
> 因此**不能**把 `sub_C78740` 當成純函式——它依賴呼叫者先填好 `a4`。

`sub_C78740` 簽章（注意 Hex-Rays 的 `__thiscall` + 參數順序）：

```c
int __thiscall DecodePacket(int this,      // ECX = coder
                            char *Src,      // [ebp+8]  環形緩衝區
                            WORD tail,      // [ebp+0xC] 讀取位置
                            int a4,         // [ebp+0x10] 已編碼主體（就地解密）
                            WORD a5,        // [ebp+0x14] 主體長度
                            int a6)         // [ebp+0x18] 輸出 num 的位置（2 bytes）
```

---

### 1.4.1 裸模式的實際位元組（★★★ 已用真實 `sub_C78BA0` 驗證）

前面 §1.4 說裸模式「封包只有 num(2) + payload」——**這是不精確的**。
實際的 `sub_C72AF0` 一定會先配置 `len+8` 的緩衝區，寫入 `[4..5]=num`、`[6..7]=len`，
再呼叫 `sub_C78BA0`。而 `sub_C78BA0` 在 `[+4]≠0`、`[+8]==0` 時只是把 8-byte 標頭
重排回原位（金鑰全為 0），所以**線路上仍然是 8 bytes 標頭**：

```
[0..3] = 00 00 00 00        （tag 金鑰為 0，roll 後仍為 0）
[4..5] = num  (LE u16)
[6..7] = len  (LE u16)
[8..]  = payload（明文，不加密）
```

⇒ **握手封包（#10/#11/#12）與遊戲封包用同一個 8-byte 框架，差別只在於沒加密。**

驗證（`analysis/verify_handshake.py`，5/5）：
```
  num=10     len=0    identity OK
  num=11     len=16   identity OK
  num=65535  len=40   identity OK
```

> **★ 另一個陷阱：`InitializeInstance` 會把 `[+4]` 與 `[+8]` 重設為 0。**
> `ProcessCoderPacket` 的順序是 `InitializeInstance()` → `unbuffered(+8,1)` →
> `SetOwningNode(+4,1)`，所以初始化之後才設旗標。若先設旗標再初始化，
> coder 會停在「什麼都不做」的狀態（表現為送出的封包完全不加密）。

---

### 1.5 標頭 tag 驗證（防偽 / 斷線判定）

```c
// sub_C78E50
BOOL CheckTag(int this, unsigned int tag)
{
    int v3 = *(int*)(this + 0x90) + 1;
    *(int*)(this + 0x90) = v3;
    return v3 == (*(int*)(this + 0x54) ^ tag);
}
```

失敗時（`DecodePacket` 回傳 -1）：

```c
GetLocalTime(&st);
sprintf(Buffer, "%04u_%02u_%02u_%02u_%02u_%02u_LogOut_CheckTag_Failed.log", ...);
v7 = sub_C73060();               // 取得全域 ostream
nullsub_28(v7, Buffer, "_WRITE_GAME_ID : TCPDisconnect - FALSE == CheckTag(ulSequenceNumber) Number = %ld!", v16);
return -1;
```

`sub_C72330` 收到 -1 後再寫一份 `..._LogOut_DecodePacket_returns_Fail.log` 並 `sub_C728F0(this)` 斷線。

**⇒ 伺服器只要 tag 算錯一次，客戶端就立刻斷線並在遊戲目錄留下 log 檔。**
這是除錯時最好用的觀測點。

> 註：`nullsub_28` 的實際簽章由 IAT 與堆疊推導為
> `void nullsub_28(void *pOstream, const char *filename, const char *fmt, ...)`，
> 內部為 `std::ofstream` 開檔並寫入。它的名字是 IDA 誤判（原本是匯入指標）。

---

### 1.6 主體加密：4-byte 分塊 XOR + 尾端特例

**出向（Encode）**：主體金鑰 `K4 = dword[+0x68]`

```
i = 8; rem = L
while (rem >= 8) { pkt[i+0..3] ^= K4; pkt[i+4..7] ^= K4; i += 8; rem -= 8; }
while (rem >= 4) { pkt[i+0..3] ^= K4;                  i += 4; rem -= 4; }
switch (rem) {
  case 1: pkt[i] ^= byte[+0x5C]; break;
  case 2: pkt[i..i+1] ^= word[+0x5E]; break;          // ★ 整個 word，不是只取高byte
  case 3: pkt[i..i+1] ^= word[+0x5E]; pkt[i+2] ^= byte[+0x64]; break;
}
```

**入向（Decode）**：主體金鑰 `r4 = dword[+0x84]`

```
i = 0; rem = L
while (rem >= 8) { out[i+0..3] ^= r4; out[i+4..7] ^= r4; i += 8; rem -= 8; }
while (rem >= 4) { out[i+0..3] ^= r4;                    i += 4; rem -= 4; }
switch (rem) {
  case 1: out[i] ^= byte[+0x74]; break;
  case 2: out[i..i+1] ^= word[+0x76]; break;
  case 3: out[i..i+1] ^= word[+0x76]; out[i+2] ^= byte[+0x78]; break;
}
```

> **★ 我最初把 case 2/3 寫成「低 byte 用 K1、高 byte 用 K2 的高 byte」，
> 這是錯的。** 反編譯碼寫的是 `*(_WORD *)a4 ^= *(_WORD *)(this + 118)`，
> 即整個 16-bit word 一起 XOR。以 unicorn 執行真實機器碼比對後才修正。
> 這個 bug 會讓「長度 mod 4 == 2 或 3」的封包全部解密失敗——
> 而這種封包在遊戲中佔了約 50%，所以症狀是「一半的封包壞掉」。

---

### 1.7 金鑰滾動（每包一次）

**出向**（`sub_C78BA0` 尾端）：

```c
byte[+0x5C]  += (byte[+0xF8])++;     // [+0xF8] 自己也會 +1
word[+0x5E]  += (word[+0xFA])++;
byte[+0x64]  += (byte[+0xFC])++;
dword[+0x68] += (dword[+0x108])++;
```

**入向**（`sub_C78740` 尾端）：

```c
byte[+0x74]  += (byte[+0x10C])++;
word[+0x76]  += (word[+0x10E])++;
byte[+0x78]  += (byte[+0x114])++;
dword[+0x84] += (dword[+0x118])++;
```

初始的步進值：`[+0xF8]=5, [+0xFA]=1, [+0xFC]=9, [+0x108]=0x3FF`；
`[+0x10C]=0x1F, [+0x10E]=0x0C, [+0x114]=3, [+0x118]=0x0B`。

因為步進值本身每包 +1，所以金鑰是**二次成長**：
第 n 包後的 `K4 += n*0x3FF + n(n-1)/2`。

**⇒ 只要漏掉任何一包（不管方向），後續全部解不開。**
伺服器必須嚴格「一進一出」計數，且**不能重送**。

---

### 1.8 完整 Server 端演算法（可直接移植到 TypeScript）

```ts
class ServerCoder {
  x: number;                       // skey ^ ckey
  ctrDec: number;                  // 客戶端出向序號（我方的入向）
  ctrEnc: number;                  // 客戶端入向序號（我方的出向）
  kDec = { b1:0, w2:0, b3:0, d4:0, s1:0, s2:0, s3:0, s4:0 };
  kEnc = { b1:0, w2:0, b3:0, d4:0, s1:0, s2:0, s3:0, s4:0 };

  constructor(skey: number, ckey: number) { /* 見 §1.3，用同一組常數表算出 */ }

  /** 收：Client→Server，frame 是含 8-byte 標頭的完整封包 */
  decode(frame: Uint8Array): { id: number; body: Uint8Array } | null {
    const k = this.kDec;
    const tag = frame[0] | (frame[3] << 8) | (frame[2] << 16) | (frame[5] << 24);
    if (((this.ctrDec + 1) >>> 0) !== (this.x ^ tag)) return null;  // CheckTag 失敗
    this.ctrDec = (this.ctrDec + 1) >>> 0;

    const id  = ((frame[1] | (frame[6] << 8)) ^ k.w2) & 0xffff;   // lo@B1 hi@B6
    const len = ((frame[7] | (frame[4] << 8)) ^ k.w2) & 0xffff;   // lo@B7 hi@B4
    if (frame.length < 8 + len) return null;

    const out = frame.slice(8, 8 + len);
    this.xorBlock(out, 0, len, k);
    this.roll(k);
    return { id, body: out };
  }

  /** 送：Server→Client */
  encode(id: number, body: Uint8Array): Uint8Array {
    const k = this.kEnc, L = body.length;
    this.ctrEnc = (this.ctrEnc + 1) >>> 0;
    const T = (this.x ^ this.ctrEnc) >>> 0;
    const nv = (id ^ k.w2) & 0xffff, lv = (L ^ k.w2) & 0xffff;
    const h = new Uint8Array(8);
    h[3] = T & 0xff; h[7] = (T >>> 8) & 0xff;   // S->C tag order (3,7,1,5)
    h[1] = (T >>> 16) & 0xff; h[5] = (T >>> 24) & 0xff;
    h[0] = nv >>> 8; h[6] = nv & 0xff;          // num: hi@B0, lo@B6
    h[2] = lv & 0xff; h[4] = lv >>> 8;          // len: lo@B2, hi@B4
    const out = new Uint8Array(8 + L);
    out.set(h, 0); out.set(body, 8);
    this.xorBlock(out, 8, L, k);
    this.roll(k);
    return out;
  }

  private xorBlock(b: Uint8Array, off: number, L: number, k: any) {
    let i = off, rem = L;
    while (rem >= 4) {
      b[i] ^= k.d4 & 0xff; b[i+1] ^= (k.d4 >>> 8) & 0xff;
      b[i+2] ^= (k.d4 >>> 16) & 0xff; b[i+3] ^= (k.d4 >>> 24) & 0xff;
      i += 4; rem -= 4;
    }
    if (rem === 1) b[i] ^= k.b1;
    else if (rem === 2) { b[i] ^= k.w2 & 0xff; b[i+1] ^= k.w2 >>> 8; }
    else if (rem === 3) {
      b[i] ^= k.w2 & 0xff; b[i+1] ^= k.w2 >>> 8; b[i+2] ^= k.b3;
    }
  }

  private roll(k: any) {
    k.b1 = (k.b1 + k.s1) & 0xff; k.s1 = (k.s1 + 1) & 0xff;
    k.w2 = (k.w2 + k.s2) & 0xffff; k.s2 = (k.s2 + 1) & 0xffff;
    k.b3 = (k.b3 + k.s3) & 0xff; k.s3 = (k.s3 + 1) & 0xff;
    k.d4 = ((k.d4 + k.s4) >>> 0); k.s4 = (k.s4 + 1) >>> 0;
  }
}
```

Python 參考實作（已通過驗證）：`analysis/tcp_coder.py` 的 `ServerCoder`。

---

### 1.9 驗證報告

`analysis/verify_coder.py` 的輸出：

```
S->C : 300/300 packets accepted by the real client decoder
C->S : 300/300 packets decoded by the server model
```

驗證方法：
1. `ServerCoder.srv_encode()` 產生封包 → 寫進 unicorn 的環形緩衝區 →
   呼叫**真實 exe 位址** `0x00C78660`(GetPacketLen) 與 `0x00C78740`(DecodePacket)，
   比對回傳的 num 與主體。
2. 呼叫真實 `0x00C78BA0`(EncodePacket) 產生封包 → 交給 `ServerCoder.srv_decode()`，
   比對 id 與主體。

兩方向各 300 個隨機封包（長度 0–40、ID 0–65535、內容全隨機），全數一致。

---

### 1.10 其他傳輸層事實

| 項目 | 值 / 位址 |
|---|---|
| socket 非阻塞 | `sub_C790A0(sock, 2, 1, 0, 0, 0, 1)` → `ioctlsocket(FIONBIO)` |
| 環形緩衝區 | `[this+30]`，大小 `0x8000`；`tail=[+32798]`、`avail=[+32800]` |
| coder 物件 | 嵌在 CTCPClient 內，`this + 32860`（0x805C） |
| 送包（有 ID+payload） | `sub_C72AF0(client, num, len, data, *err)` → `num` 先寫 `[+4]`、`len` 寫 `[+6]`，再 `Encode`，再 `WSASend` |
| 送包（固定 18 bytes） | `sub_C72940(client, num, a3, a4, a5)` → 18B 緩衝，`[+2]=num, [+3]=10, [+4]=a3, [+10]=a4, [+14]=a5` |
| 全域送包 API | `sub_C6E600(id, len, data)` / `sub_C6E650(id, x, y, z)` → 走 `dword_11FAA60` |
| 收包輪詢 | `sub_C71FA0` → `select()` + `recv()` → `sub_C6ED50(lock)` |
| 解包迴圈 | `sub_C72330` → `GetPacketLen` → `DecodePacket` → `ProcessCoderPacket` |
| 斷線 | `sub_C728F0` → `shutdown(sock,2)` + `closesocket` + `[+4]=0` |
| 錯誤 log | `%04u_%02u_%02u_%02u_%02u_%02u_LogOut_*.log` 共 6 種 |
| 心跳 / 逾時 | `sub_C72E70(client, 5)`（斷線時把 `5` 推入事件佇列） |

**全域物件位址**：
- `dword_11FAA60` — 主要 CTCPClient（遊戲伺服器連線）
- `dword_11FAA68` — 第二條連線（`sub_C6E650` 用第一條）
- `byte_11FAA6C` — 送包用的 critical section
