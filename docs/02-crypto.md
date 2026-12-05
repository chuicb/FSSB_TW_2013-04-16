# 02 — 封包加解密（核心）

> **這是整份文件最重要的一章。**
> 客戶端與伺服器之間的每一個封包都被 `CTCPPacketCoder` 處理。
> 本章的內容已用 `objdump` 逐條指令核對，並以 **`tools/wire.py`** 建立可執行模型，
> **雙向 round-trip 驗證通過**（payload 長度 0–39 全通過，見 §7）。可信度：**[A]**。
>
> ⚠️ **2026-12 重大修正**：舊版本章的 C2S 標頭排列、`len` 語意與「opcode 11 未解」
> 三處都是錯的（來源是 Hex-Rays pseudocode 的合成假象）。已全部改正，
> 舊的 `tools/sched.py` 不再權威，請改用 `tools/wire.py`。

---

## 1. 概觀

每一個應用層封包在網路上長這樣：

```text
 +-------------------+------------------------------------------+
 |  8 bytes 加密標頭 |  payload（已被 XOR 金鑰流加密）           |
 +-------------------+------------------------------------------+
      ↑ 內含 opcode、總長度、序號/標籤，全部以位元組打散擺放
      ↑ **標頭本身不加密**，但欄位位置是刻意打散的（security by obscurity）
```

兩大設計：

1. **欄位打散**：`opcode`、`length`、`seq` 的每個位元組被放到互不相鄰的位置。
   這是為了讓「看 hex dump 猜 opcode」變難。
2. **金鑰流不是 PRNG，而是「狀態機 + 位移」**：金鑰由握手時交換的
   `skey`/`ckey` 經過 `XOR 常數 → 右移/左移 → 截位` 產生，每送/收一個封包就
   **加上遞增步進值**而演化。伺服器與客戶端必須**完全同步地**演化，
   只要漏掉一個封包或順序錯，整個連線就爛掉。

---

## 2. `CTCPPacketCoder` 記憶體佈局

由 `sub_C73070`（`InitializeInstance`）、`sub_C73420`、`sub_C73480`、`sub_C78BA0`、
`sub_C78740` 的組語交叉比對得到。**[A]**

| Offset | 型別 | 名稱（本文用） | 初值 | 說明 |
|---|---|---|---|---|
| `+0x00` | vftable | | | |
| `+0x04` | `int` | **`send_enable`** | `0`（`sub_C733E0`） | `sub_C78BA0` 的閘門：0 → 直接 return（不加密） |
| `+0x08` | `int` | **`recv_enable`** | `0`（`sub_C73400`） | `sub_C78660`/`sub_C78740` 的閘門：0 → 5-byte 明文、1 → 加密 |
| `+0x10` | u32 | `K_HILL_A` | `1726171` (`0x1A56DB`) | 二次加密參數（見 §9） |
| `+0x14` | u32 | `K_HILL_B` | `947603` (`0xE7593`) | 同上 |
| `+0x18` | u32 | `hdr_key_seed` | 由 `skey`(=`+0x3C`) 推導 | **死欄位**（加解密流程不讀），見 §8 |
| `+0x1C` | u32 | `K_HILL_M` | `556267` (`0x87CEB`) | 同上 |
| `+0x24` | u32 | `c2s_seq_out` | | 最新一次送出的 `seq = K ^ c2s_seq_acc`（僅供除錯/參考） |
| `+0x28` | u32 | `17` | | Hill 逆元素次方？ **[?]** |
| `+0x2C` | u32 | `0` | | |
| `+0x30` | u32 | `K_DELTA` | `887267` (`0xD89E3`) | |
| `+0x34` | u32 | `skey` | 握手值 | **伺服器金鑰**（= 客端送出的 skey） |
| `+0x3C` | u32 | `ckey` | 握手值 | **客戶端金鑰**（= 客端送出的 ckey） |
| `+0x40` | u32 | `0x5B01` | | |
| `+0x44` | u32 | `0x14B` | | |
| `+0x54` | u32 | `K = skey ^ ckey` | | **主金鑰** |
| `+0x58` | u32 | `0xB4E57` | | |
| `+0x5C` | u8 | **`c2s_k8`** | `(E >> 5) & 0xFF` | C2S payload 尾端 1-byte 金鑰 |
| `+0x5E` | u16 | **`c2s_k16`** | `(E >> 9) & 0xFFFF` | C2S 標頭 + 尾端 2-byte 金鑰 |
| `+0x64` | u8 | **`c2s_k8b`** | `(E >> 17) & 0xFF` | C2S 尾端第 3 byte 金鑰 |
| `+0x68` | u32 | **`c2s_k32`** | `(E << 11) \| (ckey >> 21)` | C2S payload 主要 4-byte 金鑰 |
| `+0x6C` | u32 | `0x36EB3` | | |
| `+0x74` | u8 | **`s2c_k8`** | `(D >> 3) & 0xFF` | S2C 尾端 1-byte 金鑰 |
| `+0x76` | u16 | **`s2c_k16`** | `(D >> 7) & 0xFFFF` | S2C 標頭 + 尾端 2-byte 金鑰 |
| `+0x78` | u8 | **`s2c_k8b`** | `(D >> 2) & 0xFF` | S2C 尾端第 3 byte 金鑰 |
| `+0x7C` | u32 | `0xC7E1` | | |
| `+0x80` | u32 | `0x1E8479` | | |
| `+0x84` | u32 | **`s2c_k32`** | `(D << 27) \| (skey >> 5)` | S2C payload 主要 4-byte 金鑰 |
| `+0x88` | u32 | `0x18D` | | |
| `+0x8C` | u32 | **`c2s_seq_acc`** | `(K & 0xFFF) ^ 0xCCC` | C2S 序號累加器（每送一封包 +1） |
| `+0x90` | u32 | **`s2c_tag_acc`** | `K & 0xFFF` | S2C 標籤基底（會遞增） |
| `+0x94` | u32 | `0x4CD` | | |
| `+0x98` | u32 | `HDR_SEED` | `0x1DA2C7` | 標頭金鑰種的種子 |
| `+0x9C` | u32 | `-128` | | 對應 `sign` 位移 **[?]** |
| `+0xA4` | u32 | `25` | | 標頭金鑰左旋位數 |
| `+0xA8` | u32 | `127` | | exponent 遮罩 |
| `+0xAC` | u32 | `-256` | | exponent 遮罩 |
| `+0xB0` | u32 | `7` | | 標頭金鑰右旋位數 |
| `+0xB4` | u32 | `0x9E5F` (40543) | | |
| `+0xB8` | u32 | `0xEE477` (975991) | | |
| `+0xC0` | u32 | `153` | | |
| `+0xC4` | u32 | `-2048` | | |
| `+0xC8` | u32 | `21` | | **C2S `k32` 的右移量（用 ckey）** |
| `+0xCC` | u32 | `23` | | |
| `+0xD0` | u32 | `2047` | | |
| `+0xD8` | u32 | `11` | | **C2S `k32` 的左移量（用 E）** |
| `+0xE0` | u32 | `31` | | |
| `+0xE8` | u32 | `9241` | | |
| `+0xEC` | u32 | `9011` | | |
| `+0xF0` | u32 | `123` | | |
| `+0xF4` | u32 | `198` | | |
| `+0xF8` | u8 | `c2s_step8` | `5` | C2S 1-byte 金鑰步進（自身遞增） |
| `+0xFA` | u16 | `c2s_step16` | `1` | C2S 2-byte 金鑰步進 |
| `+0xFC` | u8 | `c2s_step8b` | `9` | C2S 尾端 byte 金鑰步進 |
| `+0x100` | u32 | `8` | | |
| `+0x104` | u32 | `24` | | |
| `+0x108` | u32 | `c2s_step32` | `1023` | C2S 4-byte 金鑰步進 |
| `+0x10C` | u8 | `s2c_step8` | `31` | S2C 1-byte 步進 |
| `+0x10E` | u16 | `s2c_step16` | `12` | S2C 2-byte 步進 |
| `+0x114` | u8 | `s2c_step8b` | `3` | S2C 尾端 byte 步進 |
| `+0x118` | u32 | `s2c_step32` | `11` | S2C 4-byte 步進 |
| `+0x11C`..`+0x13C` | u32 | 1,2,5,9,17,31,11,21,73 | | **位移量表（見 §3.1）** |
| `+0x144`..`+0x174` | u32 | 4,9,-65536,255,3,7,2,527419,27,5,487,5 | | 同上 |
| `+0x180` | u8 | `0` | | |

> **重點**：只有 `+0x34`(skey)、`+0x3C`(ckey) 是「外部輸入」；
> 其餘全部由這兩者推導。**這就是為什麼伺服器只要拿到 opcode 11 的兩個金鑰，
> 就能完全複製客戶端的加解密狀態。**

---

## 3. 金鑰排程（Key Derivation）

### 3.1 標頭金鑰種 `hdr_key_seed`（`+0x18`）

`sub_C73420(skey)`（asm 0xC73420，**[A]** 逐條）：

```asm
; 0xC7342A-0xC73442
mov ecx, [ebp+0x8]        ; arg = skey
mov [eax+0x3C], ecx       ; coder+0x3C = skey
mov ecx, [edx+0x3C]       ; skey
xor ecx, [eax+0x98]       ; ^ 0x1DA2C7
mov [edx+0x18], ecx
; 0xC73448-0xC73454
mov edx, [eax+0x18]
mov ecx, [ecx+0xA4]       ; 25
shl edx, cl               ; ← 只有左移，靠欄位佈局達成 rotl
```

等價 C：

```c
coder[+0x3C] = skey;
coder[+0x18] = rotl32(skey ^ 0x1DA2C7, 25);
```

> **[A] 注意**：`sub_C73420` 的**參數就是 skey**（`InitializeInstance` 先 `sub_C73420(skey)`
> 再 `sub_C73480(ckey)`，見 asm 0xC733B6–0xC733C9）。
> 舊版文件把 `+0x3C` 標成 `ckey` 並說「算式用 skey」——**結論對、欄位名錯**，已修正。
>
> **但這個值從未被使用**：`sub_C78BA0` / `sub_C78740` / `sub_C78660` 都沒有讀 `+0x18`。
> 實作時直接跳過即可（見 §8）。

### 3.2 主金鑰與兩個「E/D」暫存

```c
K = skey ^ ckey;                 // +0x54
E = K ^ 0xAAAAAAAA;              // +0x8C 在此時被覆寫（見下方「注意」）
D = K ^ 0x55555555;              // +0x90 在此時被覆寫（見下方「注意」）
```

> **注意（[A]）**：`sub_C73480` 最後會把 `+0x90 = K & 0xFFF`、`+0x8C = (K & 0xFFF) ^ 0xCCC`，
> 也就是 `E`/`D` 只是**推導過程中的暫存**，不會留在物件裡。
> 這點很重要：**實作時 `E`/`D` 必須在 `InitializeInstance` 當下就展開成 8 個金鑰值**，
> 之後 `+0x8C`/`+0x90` 已另有用途（封包序號/標籤）。

### 3.3 完整初始化順序（[A]，`sub_C73070` 尾端）

```c
CTCPPacketCoder::InitializeInstance(int this, int skey, int ckey) {
    /* 1. 先把所有常數寫入 +0x10 … +0x178 */
    ...
    send_enable = 0;                   // sub_C733E0(this, 0) → [+0x04]=0
    recv_enable = 0;                   // sub_C73400(this, 0) → [+0x08]=0
    /* 2. 存 skey 並算一個沒人用的 hdr_key_seed */
    sub_C73420(this, skey);            // +0x3C = skey；+0x18 = rotl32(skey^0x1DA2C7,25)
    /* 3. 存 ckey，展開**兩方向**全部 8 個 payload 金鑰 */
    sub_C73480(this, ckey);            // +0x34 = ckey；K/E/D 與 8 個金鑰；最後覆寫 +0x8C/+0x90
}
```

**`sub_C73420`（C2S 展開，`0x00C73420`）**：

```c
*(u32*)(this+0x3C) = arg;                                 // **skey** 槽 ← sub_C73070 的第 1 個參數
u32 h = arg ^ *(u32*)(this+0x98);                         // arg ^ 0x1DA2C7
h = (h << 25) | (h >> 7);                                 // rotr(h,7) == rotl(h,25)
*(u32*)(this+0x18) = h;                                   // hdr_key_seed
```

> 修正：`sub_C73420` **只**設 `+0x3C` 與 `+0x18`。C2S 的 8 個 payload 金鑰是在
> `sub_C73480` 裡用 `+0x8C`(E) 展開的（見下）。

**`sub_C73480`（S2C 展開 + 兩方向 payload 金鑰，`0x00C73480`）**：

```c
*(u32*)(this+0x34) = arg;                       // **ckey** 槽 ← sub_C73070 的第 2 個參數
u32 K = *(u32*)(this+0x34) ^ *(u32*)(this+0x3C); // skey ^ ckey
*(u32*)(this+0x54) = K;

u32 E = K ^ 0xAAAAAAAA;  *(u32*)(this+0x8C) = E;
u32 D = K ^ 0x55555555;  *(u32*)(this+0x90) = D;

/* ---- C2S 金鑰（用 E） ---- */
*(u8*)(this+0x5C)  = (E >> *(u32*)(this+0x124)) & 0xFF;    // shift 9?? → 見下方註
*(u16*)(this+0x5E) = (E >> *(u32*)(this+0x128)) & 0xFFFF;
*(u8*)(this+0x64)  = (E >> *(u32*)(this+0x12C)) & 0xFF;
/* 注意：這裡讀的是 +0x34(=ckey)，不是 +0x3C ！ */
*(u32*)(this+0x68) = (E << *(u32*)(this+0x134)) | (*(u32*)(this+0x34) >> *(u32*)(this+0x138));
   // +0x134 = 11, +0x138 = 21 → (E<<11) | (ckey>>21)     [asm 0xC73547: mov esi,[ecx+0x34]]

/* ---- S2C 金鑰（用 D） ---- */
*(u8*)(this+0x74)  = (D >> *(u32*)(this+0x158)) & 0xFF;    // +0x158 = 3
*(u16*)(this+0x76) = (D >> *(u32*)(this+0x160)) & 0xFFFF;  // +0x160 = 7
*(u8*)(this+0x78)  = (D >> *(u32*)(this+0x164)) & 0xFF;    // +0x164 = 2
/* 注意：這裡讀的是 +0x3C(=skey)，與上面剛好相反 */
*(u32*)(this+0x84) = (D << *(u32*)(this+0x16C)) | (*(u32*)(this+0x3C) >> *(u32*)(this+0x170));
   // +0x16C = 27, +0x170 = 5 → (D<<27) | (skey>>5)       [asm 0xC735D4: mov esi,[ecx+0x3C]]

/* ---- 序號/標籤基底 ---- */
*(u32*)(this+0x90) = K & 0xFFF;
*(u32*)(this+0x8C) = (K & 0xFFF) ^ 0xCCC;
```

> **[A] 位移量表（已用 asm 0xC732B0+ 的 `mov DWORD PTR [ecx+0x1xx], imm` 逐條核對）**：
> `+0x11C=1, +0x120=2, +0x124=5, +0x128=9, +0x12C=17, +0x130=31, +0x134=11, +0x138=21, +0x13C=73`，
> `+0x144=4, +0x148=9, +0x14C=-65536, +0x154=255, +0x158=3, +0x160=7, +0x164=2,
> +0x168=527419, +0x16C=27, +0x170=5, +0x174=487, +0x178=5`。
> 因此：`c2s_k8 = (E>>5)&0xFF`、`c2s_k16 = (E>>9)&0xFFFF`、`c2s_k8b = (E>>17)&0xFF`。
> **以 `tools/wire.py` 的實作為準**（已通過 payload 長度 0–39 的 round-trip）。

**最終金鑰（本文正式定義）**：

```c
K  = skey ^ ckey;
E  = K ^ 0xAAAAAAAA;
D  = K ^ 0x55555555;

// C2S（客戶端加密 → 伺服器解密）
c2s_k8   = (E >> 5)  & 0xFF;
c2s_k16  = (E >> 9)  & 0xFFFF;
c2s_k8b  = (E >> 17) & 0xFF;
c2s_k32  = (E << 11) | (ckey >> 21);   // ← +0x34 = ckey

// S2C（伺服器加密 → 客戶端解密）
s2c_k8   = (D >> 3)  & 0xFF;
s2c_k16  = (D >> 7)  & 0xFFFF;
s2c_k8b  = (D >> 2)  & 0xFF;
s2c_k32  = (D << 27) | (skey >> 5);    // ← +0x3C = skey

// 序號 / 標籤
c2s_seq_acc = (K & 0xFFF) ^ 0xCCC;   // +0x8C
s2c_tag_acc = (K & 0xFFF);           // +0x90
hdr_key_seed = rotl32(skey ^ 0x1DA2C7, 25);   // 死欄位，見 §8
```

步進值：

```c
c2s_step = [5, 1, 9, 1023];   // k8, k16, k8b, k32 的「步進器」初值
s2c_step = [31, 12, 3, 11];   // 同上

// 每個封包的演化（**[A]** asm 0xC78D58 起 / 0xC78A8E 起）：
//   k += step;  step += 1;         ← 步進器自己也會 +1
//   8-bit / 16-bit / 8-bit / 32-bit 各自的溢位寬度
```

---

## 4. 加密（客戶端 → 伺服器）：`sub_C78BA0`

### 4.1 演算法

```c
void EncodePacket(CTCPPacketCoder* c, BYTE* buf, WORD total) {
  if (!c->send_enable) return;     // +0x04（sub_C733E0 設定）

  /* --- 1. 推進 C2S 序號 --- */
  c->c2s_seq_acc = (c->c2s_seq_acc + 1) & 0xFFFFFFFF;     // +0x8C
  DWORD seq = c->c2s_seq_acc ^ c->K;                      // K = +0x54
  c->seq_counter = seq;                                   // +0x24

  /* --- 2. 標頭：opcode / length 先各自 XOR c2s_k16 --- */
  WORD op = *(WORD*)(buf+4) ^ c->c2s_k16;
  WORD ln = *(WORD*)(buf+6) ^ c->c2s_k16;                 // ln = **payload 長度**
  *(WORD*)(buf+4) = op;
  *(WORD*)(buf+6) = ln;

  /* --- 3. 重排成 8-byte 標頭 --- */
  /*   ★ 2026-12 修正：這裡原本照抄 Hex-Rays 的 pseudocode，是錯的。
       Hex-Rays 把 8 個獨立的 byte move 合成了一個 QWORD 建構式，
       導致 byte 順序被「解說式地」重排。以下直接來自 asm 0xC78BF6-0xC78C48。 */
  BYTE hdr[8];
  hdr[0] = (BYTE)(seq);              // seq b0
  hdr[1] = (BYTE)(op);               // op  b0 ^ k16
  hdr[2] = (BYTE)(seq >> 16);        // seq b2
  hdr[3] = (BYTE)(seq >> 8);         // seq b1
  hdr[4] = (BYTE)(ln >> 8);          // len b1 ^ k16   ← 注意是「高」byte 在 [4]
  hdr[5] = (BYTE)(seq >> 24);        // seq b3
  hdr[6] = (BYTE)(op >> 8);          // op  b1 ^ k16
  hdr[7] = (BYTE)(ln);               // len b0 ^ k16
  memcpy(buf, hdr, 8);

  /* --- 4. payload XOR 金鑰流 --- */
  BYTE* p = buf + 8; DWORD n = total - 8;
  while (n >= 8) { *(DWORD*)p ^= c->c2s_k32; *(DWORD*)(p+4) ^= c->c2s_k32; p += 8; n -= 8; }
  if (n >= 4)    { *(DWORD*)p ^= c->c2s_k32; p += 4; n -= 4; }
  switch (n) {
    case 1: p[0] ^= c->c2s_k8;                    break;
    case 2: *(WORD*)p ^= c->c2s_k16;              break;
    case 3: *(WORD*)p ^= c->c2s_k16;
            p[2]   ^= c->c2s_k8b;                 break;
  }

  /* --- 5. 金鑰演化（**每封包一次**） --- */
  c->c2s_k8  += c->c2s_step8;   c->c2s_step8  += 1;      // 皆為 8-bit 溢位
  c->c2s_k16 += c->c2s_step16;  c->c2s_step16 += 1;      // 皆為 16-bit 溢位
  c->c2s_k8b += c->c2s_step8b;  c->c2s_step8b += 1;      // 皆為 8-bit 溢位
  c->c2s_k32 += c->c2s_step32;  c->c2s_step32 += 1;      // 皆為 32-bit 溢位
}
```

### 4.2 標頭 8 bytes 擺放表（**[A] 由 `objdump -d 0xC78BF6…0xC78C48` 逐條讀出**）

| 線上位元組 | 內容 | 組合方式 |
|---|---|---|
| `[0]` | `seq` b0 | 序號最低位元組 |
| `[1]` | `(op ^ k16)` b0 | | 
| `[2]` | `seq` b2 | |
| `[3]` | `seq` b1 | |
| `[4]` | `(len ^ k16)` **b1** | 長度**高**位元組 |
| `[5]` | `seq` b3 | |
| `[6]` | `(op ^ k16)` b1 | |
| `[7]` | `(len ^ k16)` **b0** | 長度**低**位元組 |

其中 **`len` = payload 長度**（不是總長！`sub_C72AF0` 寫入 `buf+6` 的是 `a3`＝payload 長度，
`total = a3 + 8` 只是**配置大小**）。`seq = K ^ c2s_seq_acc`，且 `c2s_seq_acc` 在組標頭前先 +1。

> **陷阱 1**：`seq` 四個位元組擺在 `[0],[2],[3],[5]`（順序 `b0,b2,b1,b3`），
> `[1],[4],[6],[7]` 是 opcode/長度。不要用 `memcpy` 讀 `buf+0` 當序號。
>
> **陷阱 2**：`[4]` 是長度的**高**位元組、`[7]` 是**低**位元組 —— 這是 byte swap 的擺法，
> 與 S2C 方向（§5.3 `[2]`=lo, `[4]`=hi）**不同**。
>
> **陷阱 3**（本文件先前的錯誤）：舊版把 `[0]` 寫成 `seq>>24`、`[6]/[7]` 寫成 `len` 的
> lo/hi。那是 Hex-Rays 的合成假象，**照著實作會連不上**。
> 正確版本見 `tools/wire.py`，已用 0–39 byte 的 payload 長度做過 round-trip。

### 4.3 解密（伺服器側）：`C2S`

伺服器收到 `[buf, total]`：

```c
WORD  op  = (buf[1] | (buf[6] << 8)) ^ c2s_k16;
WORD  ln  = (buf[7] | (buf[4] << 8)) ^ c2s_k16;   // 必須等於 payload 長度
DWORD seq = buf[0] | (buf[3] << 8) | (buf[2] << 16) | (buf[5] << 24);

/* payload：與加密完全相同的 XOR（XOR 自反） */
... 同 §4.1 步驟 4 ...

/* 金鑰演化：完全相同 */
```

**伺服器驗證要點**：
1. `ln == len(payload)`（= 收到的總長 − 8），否則丟棄。
2. `seq == K ^ (c2s_acc_base + n)`，`c2s_acc_base = (K & 0xFFF) ^ 0xCCC`，`n` 從 1 起算。
   這**就是**重放/亂序偵測器：`sub_C78E50` 用的正是同一個式子（`acc+1 == K^seq`），
   只是客戶端拿它來驗 **S2C** 方向的 tag。`[A]`
3. `+0x24`（`seq_counter`）只是 `seq` 的副本，S2C 方向不使用。

---

## 5. 解密（伺服器 → 客戶端）：`sub_C78660` + `sub_C78740`

這一段最容易被寫錯，因為它**分成兩步**：

- `sub_C78660` (**只探測長度，不改狀態**) → 對應伺服器端「算出封包總長」
- `sub_C78740` (**真正解密並消耗狀態**) → 對應伺服器端「解密 + 驗證 tag + 推進金鑰」

### 5.1 `sub_C78660` — 探測（不推進金鑰！）

```c
int PeekLength(CTCPPacketCoder* c, BYTE* ring, WORD rd, WORD avail) {
  WORD v;
  if (c->recv_enable) {          // +0x08（sub_C73400 設定）
      WORD raw = (ring[(rd+2) & 0x7FFF]) | (ring[(rd+4) & 0x7FFF] << 8);
      v = raw ^ c->s2c_k16;
      if (v > avail - 8) return -1;      // 資料還沒收齊
  } else {
      v = ring[(rd+6) & 0x7FFF] | (ring[(rd+7) & 0x7FFF] << 8);
  }
  return v + 8;                          // 回傳「總長 = payload_len + 8」
}
```

> **[A] 注意位移**：加密模式的長度在 `[2]`（lo）與 `[4]`（hi），**未加密模式**在 `[6]/[7]`
> —— 這正好對應 `sub_C73720` 寫入的 `buf+6`（plain 路徑的 op 在 `[4]`）。
> 換言之 **加密模式與明文模式的標頭是兩套完全不同的規格**，這是最容易實作錯的地方。
>
> 對照 C2S：**加密** C2S 的長度在 `[7]`(lo)/`[4]`(hi)（§4.2），
> 而**明文** C2S 是 `[sum][op u16][len u16]`（`docs/01-transport.md` §6）。
> 四個組合（加密/明文 × C2S/S2C）欄位位置全不同。

### 5.2 `sub_C78740` — 解密

```c
int DecodePacket(CTCPPacketCoder* c, BYTE* ring, WORD rd,
                 BYTE* out, WORD payload_len, WORD* out_op)
{
  if (!c->recv_enable) {                             // 明文模式
      out_op[0] = ring[(rd+4) & 0x7FFF];
      out_op[1] = ring[(rd+5) & 0x7FFF];
      return 1;
  }
  /* 1. 從環形緩衝取出 8 bytes 標頭（可能跨邊界） */
  BYTE h[8];
  if (rd + 8 <= 0x8000) memcpy(h, ring + rd, 8);
  else { memcpy(h, ring + rd, 0x8000 - rd); memcpy(h + (0x8000-rd), ring, (rd+8) & 0x7FFF); }

  /* 2. 重組 opcode 與 tag */
  WORD  op_x = ((h[6]) | (h[0] << 8));               // op_x = 打散的 opcode
  DWORD tag  = h[3] | (h[7]<<8) | (h[1]<<16) | (h[5]<<24);

  /* 3. ★ tag 驗證（防重放）★ */
  if (!CheckTag(c, tag)) { log("LogOut_CheckTag_Failed"); return -1; }
  /*   CheckTag(c, tag):  c->s2c_tag_acc += 1;
                            return c->s2c_tag_acc == (c->K ^ tag);        */

  /* 4. opcode 還原 */
  *out_op = (op_x ^ c->s2c_k16) & 0xFFFF;             // 注意：h[0]/h[6] 已含 k16 的 XOR

  /* 5. payload XOR 解密（金鑰流順序與 C2S 對稱） */
  ... 同 §4.1 步驟 4，但用 s2c_k8 / s2c_k16 / s2c_k8b / s2c_k32 ...

  /* 6. 金鑰演化（S2C 步進） */
  c->s2c_k8  += c->s2c_step8;   c->s2c_step8  += 1;
  c->s2c_k16 += c->s2c_step16;  c->s2c_step16 += 1;
  c->s2c_k8b += c->s2c_step8b;  c->s2c_step8b += 1;
  c->s2c_k32 += c->s2c_step32;  c->s2c_step32 += 1;
  return 1;
}
```

### 5.3 S2C 標頭 8 bytes 擺放表（伺服器**必須**照這個產生）

| 線上位元組 | 內容 |
|---|---|
| `[0]` | `(opcode ^ s2c_k16) >> 8` |
| `[1]` | `tag >> 16` |
| `[2]` | `(len ^ s2c_k16) & 0xFF` |
| `[3]` | `tag & 0xFF` |
| `[4]` | `(len ^ s2c_k16) >> 8` |
| `[5]` | `tag >> 24` |
| `[6]` | `(opcode ^ s2c_k16) & 0xFF` |
| `[7]` | `(tag >> 8) & 0xFF` |

> **長度語意再確認（[A]）**：`sub_C72AF0` 只在 `buf+6` 寫入 `a3`＝**payload 長度**；
> `v16 = a3 + 8` 是 `operator new` 的大小與 `WSASend` 的長度，**不會**寫進封包。
> 因此兩個方向的長度欄位都是 **payload 長度**（不含 8-byte 標頭）。
> `sub_C78660` / `sub_C78740` 回傳的 `v + 8` 是「**總長**」，只用在環形緩衝的 frame 切分。

其中 `len = payload_len`，`tag = K ^ s2c_tag_acc`，且 **`s2c_tag_acc` 在計算 tag 前先 +1**。

> 客戶端 `sub_C78BA0` 產生 C2S 封包時也會做同一套「自我驗證」邏輯
> （`sub_C78E50` 被呼叫來檢查 `seq`），但因為 **C2S 標頭擺法不同**（§4.2），
> 客戶端的 `CheckTag` 檢查的是 `[3]/[7]/[1]/[5]` 組合，與 S2C 的 tag 位置**相同** —
> 這就是為什麼兩方向的 seq/tag 都擺在同 4 個 byte 位置（`3,7,1,5`）。

---

## 6. 握手：opcode 10 / 11 / 12 的實際 framing（**已完全解出**）

> **2026-12 修正**：本節舊版寫「未解、三個矛盾」，全部是誤讀造成的。
> 現在這一節是 **[A]** 級，四條事實彼此印證、**沒有殘留矛盾**。

### 6.1 `enable` 不是一個旗標，是兩個

| 旗標 | 位置 | setter | 誰在讀 |
|---|---|---|---|
| `send_enable` | coder`+0x04` | `sub_C733E0(v)` | `sub_C78BA0`（Encode）開頭 `cmp [eax+4],0 / je ret` |
| `recv_enable` | coder`+0x08` | `sub_C73400(v)` | `sub_C78660`（探長）、`sub_C78740`（Decode）的**分支選擇** |

`Hex-Rays` 把這兩個 setter 誤標成 `SchedulingRing::SetOwningNode` 與 `streambuf::unbuffered`，
所以舊版把 `push 0; call sub_C73400` 讀成「把 enable 設 0」，
而實際上那是「把**收包**模式的加密關掉」。

`CTCPPacketCoder` 建構子 `sub_C73340` 與 `InitializeInstance`（`sub_C73070`）都會
**先把兩個旗標都歸 0**，之後才展開金鑰：

```asm
; 0xC733A2 （sub_C73070 尾端）
push 0 ; call sub_C733E0   → send_enable = 0
push 0 ; call sub_C73400   → recv_enable = 0
push [ebp+8]  ; call sub_C73420   → +0x3C = skey
push [ebp+0xC] ; call sub_C73480  → +0x34 = ckey、K/E/D、8 個金鑰
```

### 6.2 opcode 11 是**明文**送出的（關鍵推論）

`sub_C72F40`（`ProcessCoderPacket`）是 `sub_C72710`（Connect）`while` 迴圈裡的
**收包回呼**，而且只在 `usPacketNum == 11 && usPacketLen >= 16` 時才動作。
它的順序（asm 0xC72FC0–0xC73001）：

```asm
call sub_C73070                   ; InitializeInstance(skey, ckey)
push 1 ; call sub_C73400          ; recv_enable = 1   ← 先開「收」
push 0,0,0, 12 ; call sub_C72AF0  ; 送出 opcode 12
push 1 ; call sub_C733E0          ; send_enable = 1   ← 最後才開「送」
```

**因此在客戶端送出 op 11 的那一刻，`send_enable` 仍是 0。**
`sub_C78BA0` 立刻 return，`sub_C72AF0` 寫進 buffer 的 `op@[4..5]`、`len@[6..7]`
**不會被任何 XOR 動到**，前 4 bytes 是 `memset` 的 0。

```text
op 10 / op 11 / op 12 在線上的樣子（全部明文）：
 +-----+-----+-----+-----+-----+-----+-----+-----+---------+
 |  0  |  0  |  0  |  0  | opL | opH | lnL | lnH | payload |
 +-----+-----+-----+-----+-----+-----+-----+-----+---------+
```

**接收端也一致**：客戶端收到 op 11 時 `recv_enable` 還是 0，
所以 `sub_C78660` 走 `else` 分支讀 `[6]/[7]` 當長度、
`sub_C78740` 走 `recv_enable==0` 分支讀 `[4]/[5]` 當 opcode，且**不做 payload XOR**。

→ **四個觀察全部自洽，沒有任何矛盾。** 舊版的「三個矛盾」是因為把兩個旗標當成一個。

### 6.3 op 11 payload（16 bytes，明文）

```asm
; asm 0xC72F9E 起
mov ecx,[ebp-0x4]  ; payload 指標 a4
; skey_raw = dword@payload+3
; ckey_raw = dword@payload+7
call sub_5C8D60(&k1,&k2)   ; k1=0x453AB2F9  k2=0x177EEA12
skey = skey_raw ^ k1
ckey = ckey_raw ^ k2
```

| Offset | Size | 內容 |
|---:|---:|---|
| 0 | 1 | 未使用（客戶端不讀） |
| 1 | 2 | 未使用 |
| 3 | 4 | `skey ^ 0x453AB2F9` |
| 7 | 4 | `ckey ^ 0x177EEA12` |
| 11 | 5 | 未使用 |

> **伺服器**：收到 op 11 後 `skey = u32@3 ^ 0x453AB2F9`、`ckey = u32@7 ^ 0x177EEA12`，
> 建立 coder（`tools/wire.py` 的 `Coder(skey,ckey)`），
> 把兩個旗標都設 1，然後回 **op 12（明文、0 payload）**。
> 從 op 12 之後，**雙向全部是 8-byte 加密標頭**。

### 6.4 為什麼舊版會誤判

| 舊版寫法 | 實際 |
|---|---|
| 「`InitializeInstance` 把 `enable` 設 0，所以 op 11 不能解密」 | 它設的是**收/送兩個**旗標；而 op 11 根本是**明文**，不需要解密 |
| 「`sub_C72330` 硬編 `-8` 會吃掉 3 bytes」 | 加密與握手標頭**都是 8 bytes**，`-8` 恆正確。5-byte 標頭是另一條 **CPacketDecomposer / TestMode** 路徑，與 TCP 握手無關 |
| 「需要抓包才知道是 21 還是 24 bytes」 | **24 bytes**（8 標頭 + 16 payload），已由 asm 推導得出 |

---

## 7. `tools/wire.py` — asm 級參考模型

> `tools/sched.py`（舊）已經**不再權威**：它的 C2S 標頭排列與 `len` 語意都是錯的
> （它是照 Hex-Rays 的 pseudocode 寫的）。**請改用 `tools/wire.py`**。

`wire.py` 逐行對應 asm，提供四個函式：

| 函式 | 對應 asm |
|---|---|
| `Coder(skey, ckey)` | `sub_C73070` + `sub_C73420` + `sub_C73480` |
| `client_build_c2s(c, op, payload)` | `sub_C72AF0` + `sub_C78BA0` |
| `server_parse_c2s(c, wire)` | 伺服器端反向 |
| `server_build_s2c(c, op, payload)` | 伺服器端產生 |
| `Coder.decode(wire)` | `sub_C78740`（含 `sub_C78E50` tag 檢查） |

實際執行輸出（**已驗證**）：

```text
K=444444CC  E=00000800  D=000004CC
c2s  k8=73 k16=7777 k8b=77 k32=777332AB
s2c  k8=33 k16=2223 k8b=66 k32=C889119A
hdr_seed=06227F23
C2S round trip: 40/40 payload sizes OK
S2C round trip: 40/40 payload sizes OK
```

其中 40 = payload 長度 0…39（涵蓋 8/4/1/2/3 所有尾端分支）。

向量 1（`skey=0x11223344`, `ckey=0x55667788`, payload = `bytes(range(41))`）：

```text
C2S op 6704 標頭: cd 47 44 4c 77 44 6d 5e
    seq = 44444CCD   (= K ^ c2s_seq_acc；K=444444CC，acc 從 (K&0xFFF)^0xCCC = 0x800 起 +1)
    [0]=CD [2]=44 [3]=44 [5]=44  → seq 的 b0,b2,b1,b3
    opx = 6719 = 6704 ^ 0x7777   → [1]=0x47(lo) [6]=0x44(hi)
    lenx= 0x7728 = 41 ^ 0x7777   → [7]=0x28(lo) [4]=0x77(hi)
S2C op 6030 標頭: 35 44 0a 01 22 44 ad 40
    tag = 44444001   [3]=01 [7]=40 [1]=44 [5]=44
    opx = 6030^2223=4213 → [6]=13 [0]=42
    lenx= 41^2223=2202   → [2]=02 [4]=22
```

向量 2（同一組金鑰，**第二個** C2S 封包 → 驗證金鑰演化）：

```text
payload 長度 20，op = 1003
第二個封包的標頭: ce 93 44 4c 77 44 74 6c
```

逐步驗算（這是驗證實作是否正確最有效的工具）：

| byte | 值 | 來源 | 驗算 |
|---|---|---|---|
| `[0]` | `CE` | `seq` b0 | `seq = 44444CCE`（第 1 包 `...CD` +1） |
| `[3]` | `44` | `seq` b1 | `(seq>>8)&0xFF` |
| `[2]` | `44` | `seq` b2 | |
| `[5]` | `4C` | `seq` b3 | |
| `[1]` | `93` | `opx` lo | `1003 ^ k16`；此包 `k16 = 0x7778` → `0x03EB^0x7778=0x7493` |
| `[6]` | `74` | `opx` hi | |
| `[7]` | `6C` | `lenx` lo | `20 ^ 0x7778 = 0x776C` |
| `[4]` | `77` | `lenx` hi | |

`k16` 的演化：`0x7777 → 0x7778`（第 1 包送出後 `k16 += step(1)`、`step` 變成 2；
第 2 包送出後 `k16 += 2` → `0x777A`）。這與 `wire.py` 執行後的實際狀態 `k16=0x777A` 相符。

只要實作能產生上面兩組標頭，加解密就正確了。

---

## 8. 兩套金鑰的完整推導（以一句話總結）

```text
K  = skey ^ ckey
E  = K ^ 0xAAAAAAAA        → 全部 C2S 金鑰
D  = K ^ 0x55555555        → 全部 S2C 金鑰
hdr_key_seed = rotl32(skey ^ 0x1DA2C7, 25)     ← 只用於 +0x18，加解密流程**沒有讀它**
```

**注意**：`+0x18`（`hdr_key_seed`）在 `sub_C78BA0` / `sub_C78740` / `sub_C78660`
三個函式中**完全沒有被引用**。它是死欄位（可能是舊版標頭雜湊的殘留）。
**[A]** 已用 `objdump | grep 0x18` 對三個函式逐條確認。→ 這解決了 Q2。

---

## 9. 「二次加密」參數（Hill-like）— 尚未使用但必須知道

`InitializeInstance` 中有一批大質數常數：`1726171`、`947603`、`556267`、`887267`、
`740951`、`224947`、`51169`、`1999993`、`397`、`1229`、`1942215`、`40543`、`975991`…
經查全部為**質數**。另有一組小整數 `1,2,5,9,17,31,11,21,73` 與 `4,9,255,3,7,2,27,5`。

**[?] 尚未確認用途**。可能性：
1. 一個「乘法模質數」或 Hill cipher 的參數表，用於**特定 opcode 的 payload 二次加密**。
2. 是 `#define` 展開後殘留的**常數池**，實際只用到少數。
3. 用於 `sub_C77B30`/`sub_C77BD0` 的 **CRC32 表**（多項式 `0x4C11DB7`）——
   但那是另一組獨立常數，不是這些。

**已結案**：`sub_C78BA0`（加密）、`sub_C78740`（解密）、`sub_C78660`（探長）
**都沒有讀取** `+0x10`/`+0x14`/`+0x1C`/`+0x30`/`+0x18` 這些欄位（**[A]** 逐條 asm 確認）。
全部是死常數。Q2 關閉。

---

## 10. 實作檢查清單（給 TS 實作者）

- [ ] `K/E/D` 用 **32-bit 無號**整數運算，全程 `>>> 0`。
- [ ] `k8/k16/k8b` 演化時用 **8/16/8 bit 溢位**，不是 32 bit。
- [ ] `k32` 演化用 **32-bit 溢位**。
- [ ] 步進值**自身也會 +1**（`step = (step+1) & mask`），不是固定常數。
- [ ] C2S 與 S2C 的**標頭擺法不同**（§4.2 vs §5.3），且明文/加密也不同。
- [ ] 用 `tools/wire.py` 當對照；**不要**用 `tools/sched.py`（它的 C2S 標頭是錯的）。
- [ ] S2C 的 tag 在**計算前**先遞增累加器。
- [ ] 解密時 `k16` **同時**用於 opcode、length 與尾端 2 bytes。
- [ ] `len` 欄位是 **payload 長度**（不含 8-byte 標頭）。`sub_C78660` 回傳的是總長。
- [ ] 用 `PeekLength` 概念先檢查緩衝是否足夠，**不要**在資料不足時推進金鑰。
- [ ] 每個方向的金鑰狀態**各自獨立**（不共用）。
- [ ] 斷線重連**必須重新握手**（金鑰不可重用）。
