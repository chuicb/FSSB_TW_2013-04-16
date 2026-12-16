# Packet 線上格式：編碼、金鑰與置換

[TCP 讀法](../tcp.md) · [按 ID 查收發](opcodes.md) · [場上訊息](peer.md) · [工具](../../tools/audit/packet_wire.py)

資料來自 `old_sourcefile/CTCPPacketCoder.cpp`、`CUDPPacketCoder.cpp` 與受審版 `FreeStyleU_DEVM.exe.c` 的 coder 函式。
兩份實作互為**鏡像**：`old_sourcefile` 是連線另一端的寫法，函式與欄位命名對調，但線上的位元組序列一致。
本頁的「送出」是客戶端送出（c-stream），「接收」是客戶端接收（s-stream）。沒有實際封包樣本；以下是靜態證據與逐位重算。

## 8-byte 標頭的兩個置換

編碼前的框是 [8-byte 加 body](../tcp.md)：`[0..3]` 零、`[4..5]` ID、`[6..7]` body 長度。
`cmd`、`len` 先與本流的 2-byte 鑰 XOR，再依下表重排；4 個 tag 位元組來自 `tag = 計數 ^ cs_key`。
兩流的置換**不同**，各自解讀對端的編碼；`tag[3]` 與 `len.hi` 兩流都在 wire[5]、wire[4]。

| 流向 | wire | 內容 | 編碼前位置 |
| --- | --- | --- | --- |
| 送出 c-stream | 0 | tag[0] | – |
| 送出 c-stream | 1 | cmd.lo ^ c2_key | 編碼前框 [4] |
| 送出 c-stream | 2 | tag[2] | – |
| 送出 c-stream | 3 | tag[1] | – |
| 送出 c-stream | 4 | len.hi ^ c2_key | 編碼前框 [7] |
| 送出 c-stream | 5 | tag[3] | – |
| 送出 c-stream | 6 | cmd.hi ^ c2_key | 編碼前框 [5] |
| 送出 c-stream | 7 | len.lo ^ c2_key | 編碼前框 [6] |
| 接收 s-stream | 0 | cmd.hi ^ s2_key | 編碼前框 [5] |
| 接收 s-stream | 1 | tag[2] | – |
| 接收 s-stream | 2 | len.lo ^ s2_key | 編碼前框 [6] |
| 接收 s-stream | 3 | tag[0] | – |
| 接收 s-stream | 4 | len.hi ^ s2_key | 編碼前框 [7] |
| 接收 s-stream | 5 | tag[3] | – |
| 接收 s-stream | 6 | cmd.lo ^ s2_key | 編碼前框 [4] |
| 接收 s-stream | 7 | tag[1] | – |

body 從 wire[8] 起：每 8 bytes 兩個 32-bit XOR（4-byte 鑰），滿 4 bytes 一個 32-bit XOR，
尾 3/2/1 bytes 依序用 2+1-byte 鑰、2-byte 鑰、1-byte 鑰。收端同一規則再 XOR 一次即還原。

## 金鑰：InitializeInstance 兩參數

握手 `11` 的 body `+3`、`+7` 兩段 4 bytes（little-endian DWORD）各 XOR 一個**寫死掩碼**後，才是 `skey`、`ckey`，
交給 `CTCPPacketCoder::InitializeInstance`（`C73070`）；掩碼來自 `sub_5C8D60`（`.c` L319603，兩個常數，與時間/亂數無關）：
`skey = body[3..6] ^ 0x453AB2F9`、`ckey = body[7..10] ^ 0x177EEA12`（證據：`ProcessCoderPacket` `.c` L1108666–1108686，
並由 `packet_wire.check()` 斷言 `.c` 含 `*a1 = 1161474809;`/`*a2 = 394193426;`）。握手 10/11/12 走明碼通道；
11 的 body 其餘欄位客戶端不讀。
下表示例取 skey=`0x12345678`、ckey=`0x9abcdef0`；`cs_key = c_key ^ s_key` 是 tag 與計數初值的根。

| 名稱 | 公式 | 示例值 |
| --- | --- | --- |
| cs_key | `c_key ^ s_key` | 2290649224 |
| c_tag0 | `cs_key ^ 0xAAAAAAAA` | 572662306 |
| s_tag0 | `cs_key ^ 0x55555555` | 3722304989 |
| c1_key | `(c_tag0 >> 5) &amp; 0xff` | 17 |
| c2_key | `(c_tag0 >> 9) &amp; 0xffff` | 4369 |
| c3_key | `(c_tag0 >> 17) &amp; 0xff` | 17 |
| c4_key | `(c_tag0 &lt;&lt; 11) &#124; (c_key >> 21)` | 286332117 |
| s1_key | `(s_tag0 >> 3) &amp; 0xff` | 187 |
| s2_key | `(s_tag0 >> 7) &amp; 0xffff` | 48059 |
| s3_key | `(s_tag0 >> 2) &amp; 0xff` | 119 |
| s4_key | `(s_tag0 &lt;&lt; 27) &#124; (s_key >> 5)` | 3901858483 |
| c 流計數初值 | `(cs_key &amp; 0xfff) ^ 0xccc` | 1092 |
| s 流計數初值 | `cs_key &amp; 0xfff` | 2184 |

## 計數、tag 與每包演化

* 送出計數每包**先加一**再取 `tag = 計數 ^ cs_key`，4 bytes 全進標頭。接收計數每包先加一，驗 `計數 == tag ^ cs_key`。
* 兩流計數**不共用**：c-stream 起點 `(cs_key & 0xfff) ^ 0xccc`，s-stream 起點 `cs_key & 0xfff`。檢查失敗即斷線，寫 `LogOut_CheckTag_Failed.log`。
* 每包（含收端還原後）四把流鑰各自 `+= inc++`：1/3-byte 鑰為 BYTE 溢進、2-byte 鑰為 WORD 溢進、4-byte 鑰 32-bit；
  c 流 inc 初值 `5,1,9,1023`，s 流 `31,12,3,11`，inc 自身也每次加一並按寬度溢進。**漏收一包即永久失步。**

## 物件欄位表

`InitializeInstance` 的常數存入（依 .c 存入順序），加已確認用途的派生欄。`m_bEncrypt/m_bDecrypt` 建構時為 0；
[握手](../tcp.md)第二步後收端啟用，送 `12` 後送端才啟用——`10`、`11`、`12` 三包**都在明碼**。

| 位移 | 大小 | 名稱 | 初值 | 用途 |
| --- | --- | --- | --- | --- |
| +4 | 4 | m_bEncrypt | 0 | 送出啟用；握手第三步後設 1 |
| +8 | 4 | m_bDecrypt | 0 | 接收啟用；握手第二步後設 1 |
| +24 | 4 | key | ROTR32(s1 ^ s_key, 7) | GenKey 產物，未見 codec 使用 |
| +36 | 4 | tag | cs_key ^ ++送出計數 | GenTag 產物，8-byte 標頭的 4 個 tag 位元組來源 |
| +52 | 4 | c_key | ckey（握手 body +7） | InitializeInstance 第二參數 |
| +60 | 4 | s_key | skey（握手 body +3） | InitializeInstance 第一參數 |
| +84 | 4 | cs_key | c_key ^ s_key | tag 掩碼與計數初值來源 |
| +92 | 1 | c1_key | (c_tag0 >> 5) &amp; 0xff | c_tag0 = cs_key ^ 0xAAAAAAAA；c 流 body 1-byte 尾 |
| +94 | 2 | c2_key | (c_tag0 >> 9) &amp; 0xffff | c 流 cmd/len 與 2-byte 尾 |
| +100 | 1 | c3_key | (c_tag0 >> 17) &amp; 0xff | c 流 3-byte 尾的第 3 位元組 |
| +104 | 4 | c4_key | (c_tag0 &lt;&lt; 11) &#124; (c_key >> 21) | c 流 body 4/8-byte 塊 |
| +116 | 1 | s1_key | (s_tag0 >> 3) &amp; 0xff | s_tag0 = cs_key ^ 0x55555555；s 流 body 1-byte 尾 |
| +118 | 2 | s2_key | (s_tag0 >> 7) &amp; 0xffff | s 流 cmd/len 與 2-byte 尾 |
| +120 | 1 | s3_key | (s_tag0 >> 2) &amp; 0xff | s 流 3-byte 尾的第 3 位元組 |
| +132 | 4 | s4_key | (s_tag0 &lt;&lt; 27) &#124; (s_key >> 5) | s 流 body 4/8-byte 塊 |
| +140 | 4 | c_tag | (cs_key &amp; 0xfff) ^ 0xccc | c 流兩端計數初值；送出前加一，tag = 計數 ^ cs_key |
| +144 | 4 | s_tag | cs_key &amp; 0xfff | s 流兩端計數初值；CheckTag 前加一，失敗登出 |
| +16 | 4 | 1726171 | 常數 | Encryption.h 其餘常數 |
| +20 | 4 | 947603 | 常數 | – |
| +28 | 4 | 556267 | 常數 | – |
| +40 | 4 | 17 | 常數 | – |
| +44 | 4 | 0 | 常數 | – |
| +48 | 4 | 887267 | 常數 | – |
| +64 | 4 | 23297 | 常數 | – |
| +68 | 4 | 331 | 常數 | – |
| +88 | 4 | 740951 | 常數 | – |
| +96 | 4 | 0 | 常數 | – |
| +108 | 4 | 224947 | 常數 | – |
| +124 | 4 | 51169 | 常數 | – |
| +128 | 4 | 1999993 | 常數 | – |
| +136 | 4 | 397 | 常數 | – |
| +148 | 4 | 1229 | 常數 | – |
| +152 | 4 | 1942215 | s1 | GenKey：key = ROTR32(s1 ^ s_key, 7) |
| +156 | 4 | 4294967168 | 常數 | 0xFFFFFF80 |
| +164 | 4 | 25 | s3n | GenKey 左旋位數 |
| +168 | 4 | 127 | 常數 | – |
| +172 | 4 | 4294967040 | 常數 | 0xFFFFFF00 |
| +176 | 4 | 7 | s4n | GenKey 右旋位數（s3n+s4n=32） |
| +180 | 4 | 40543 | 常數 | – |
| +184 | 4 | 975991 | 常數 | – |
| +192 | 4 | 153 | 常數 | – |
| +196 | 4 | 4294965248 | 常數 | 0xFFFFF800 |
| +200 | 4 | 21 | 常數 | – |
| +204 | 4 | 23 | 常數 | – |
| +208 | 4 | 2047 | 常數 | – |
| +216 | 4 | 11 | 常數 | – |
| +224 | 4 | 31 | 常數 | – |
| +232 | 4 | 9241 | 常數 | – |
| +236 | 4 | 9011 | 常數 | – |
| +240 | 4 | 123 | 常數 | – |
| +244 | 4 | 198 | 常數 | – |
| +248 | 1 | 5 | c1_inc | c1_key 每包後 +=，BYTE 溢進 |
| +250 | 2 | 1 | c2_inc | c2_key 每包後 +=，WORD 溢進 |
| +252 | 1 | 9 | c3_inc | c3_key 每包後 +=，BYTE 溢進 |
| +256 | 4 | 8 | 常數 | – |
| +260 | 4 | 24 | 常數 | – |
| +264 | 4 | 1023 | c4_inc | c4_key 每包後 += |
| +268 | 1 | 31 | s1_inc | s1_key 每包後 +=，BYTE 溢進 |
| +270 | 2 | 12 | s2_inc | s2_key 每包後 +=，WORD 溢進 |
| +276 | 1 | 3 | s3_inc | s3_key 每包後 +=，BYTE 溢進 |
| +280 | 4 | 11 | s4_inc | s4_key 每包後 += |
| +284 | 4 | 1 | 常數 | – |
| +288 | 4 | 2 | 常數 | – |
| +292 | 4 | 5 | c_shift1 | c1_key = (c_tag0 >> 5) &amp; 0xff |
| +296 | 4 | 9 | c_shift2 | c2_key = (c_tag0 >> 9) &amp; 0xffff |
| +300 | 4 | 17 | c_shift3 | c3_key = (c_tag0 >> 17) &amp; 0xff |
| +304 | 4 | 31 | 常數 | – |
| +308 | 4 | 11 | c_shift4 | c4_key 左移位數 |
| +312 | 4 | 21 | c_shift5 | c4_key 併入 c_key 的右移位數（與 c_shift4 和為 32） |
| +316 | 4 | 73 | 常數 | – |
| +324 | 4 | 4 | 常數 | – |
| +328 | 4 | 9 | 常數 | – |
| +332 | 4 | 4294901760 | 常數 | 0xFFFF0000 |
| +340 | 4 | 255 | 常數 | 0xFF |
| +344 | 4 | 3 | s_shift1 | s1_key = (s_tag0 >> 3) &amp; 0xff |
| +352 | 4 | 7 | s_shift2 | s2_key = (s_tag0 >> 7) &amp; 0xffff |
| +356 | 4 | 2 | s_shift3 | s3_key = (s_tag0 >> 2) &amp; 0xff |
| +360 | 4 | 527419 | 常數 | 0x80C3B |
| +364 | 4 | 27 | s_shift4 | s4_key 左移位數 |
| +368 | 4 | 5 | s_shift5 | s4_key 併入 s_key 的右移位數（與 s_shift4 和為 32） |
| +372 | 4 | 487 | 常數 | 0x1E7 |
| +376 | 4 | 5 | 常數 | – |
| +384 | 1 | 0 | 常數 | – |

## UDP：20-byte 頭、固定金鑰

`CUDPPacketCoder` 不亂序：20-byte 頭逐欄 XOR，欄位位置不變。金鑰寫死在 `GenKey`：
`m_KeySrc0 = 28109`（s）、`m_KeySrc1 = 17459`（c），`m_Tag = (28109 ^ 17459) ^ 0xAAAAAAAA`，
shifts `(5, 9, 17, 11, 21)` 與 c 流相同；算出 m_Key1=`0x1a`、m_Key2=`0x5541`、m_Key3=`0x55`、m_Key4=`0x541aa000`。
原始碼的韓文註解留著「之後再改 key」——**沒有改**。body 的 XOR 規則與 TCP 相同，但用 m_Key1..4 且不演化。

| 位移 | 大小 | 欄位 | XOR 鑰 | 註 |
| --- | --- | --- | --- | --- |
| 0 | 4 | CertCode | m_Key4 | 建構時寫 PACKET_CERT_CODE |
| 4 | 2 | Command | m_Key2 | – |
| 6 | 2 | PacketType | m_Key2 | Normal / Reliable / Ack |
| 8 | 2 | PacketID | m_Key2 | reliable 的序號 |
| 10 | 4 | SendTime | m_Key4 | – |
| 14 | 2 | PeerID | m_Key2 | – |
| 16 | 2 | DelaySimulateTime | m_Key2 | – |
| 18 | 2 | DataLength | m_Key2 | body 長度，不含 20-byte 頭 |
| – | 1 | m_Key1 | 0x1a | (m_Tag >> 5) &amp; 0xff |
| – | 2 | m_Key2 | 0x5541 | (m_Tag >> 9) &amp; 0xffff |
| – | 1 | m_Key3 | 0x55 | (m_Tag >> 17) &amp; 0xff |
| – | 4 | m_Key4 | 0x541aa000 | (m_Tag &lt;&lt; 11) &#124; (17459 >> 21) |

## 對讀與限制

* `old_sourcefile/CTCPPacketCoder.cpp` 的 `EncodePacket`/`DecodePacket` 與受審版互為鏡像：
  以它們各自解讀**對端**編碼的框，位元組序完全吻合（本工具的 round-trip 就是這組合）。
* `Encryption.h` 不在 `old_sourcefile`；shifts、incs 與 `s1/s3n/s4n` 由 `C73070` 的常數存入還原。
* 靜態證據：沒有實機封包樣本，不證明伺服器實作版本、重連後的計數續用或 UDP 的 Reliable/Ack 重送策略。
  這不是連線器，也不提供繞過認證的方法。
