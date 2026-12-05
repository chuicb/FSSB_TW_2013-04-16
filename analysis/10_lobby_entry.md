# 第 10 章：大廳進入 —— 客戶端自己送什麼

> 第 7–9 章一直在問「伺服器該送什麼」，這章回答另一半：
> **客戶端進入大廳時自己會送什麼**。
>
> 結論：**6167（空包）和 7415（`0xFFFFFFFF`）**，兩個都是**只送不收**，
> 伺服器唯一要做的事是「安靜接受」。

---

## 10.1 怎麼找的

`sub_C6E600` 是送包入口（`(id, len, ptr)`）。全檔掃它的 `E8` 呼叫點，
共 **954 個**，分佈在 585 個函式。

接著只挑大廳**進入**那條路徑：`CInterfaceLayer_Lobby` 的 `vtable[41]`
= `sub_6EE640`（第 8 章確認它是「進入」hook）。它裡面剛好有 **2 個**送包點：

```
  0x6EF7CC   push 0x1817          ; id 6167
  0x6F0067   push 0x1CF7          ; id 7415
```

反編譯碼：

```c
370564  v170 = sub_C6E600(6167, 0, v160);
370566  sub_C6E650(32118, 6167, v170, v162[0]);

370683  v134 = sub_C6E600(7415, v132 - (_BYTE *)&v131, &v131);
370685  sub_C6E650(32118, 7415, v134, v133);
```

`sub_C6E650` 只是 log（第 2 個參數 32118 是 tag），真正的封包是
`sub_C6E600` 那兩個。

---

## 10.2 6167：空的

```c
v170 = sub_C6E600(6167, 0, v160);
```

長度是**字面上的 0**。payload 指標 `v160` 根本不會被讀。

⇒ 一個 8 bytes 的純標頭（id=6167, len=0）。
這是最典型的「我進來了」ping。

---

## 10.3 7415：固定 4 bytes 的 `0xFFFFFFFF`

長度是 `v132 - &v131`，也就是「游標 - 起點」。看它的建構機器碼
（`0x6EFFEA`–`0x6F0062`）：

```
6effea  mov  dword ptr [ebp-0x20CC], 0xFFFFFFFF   ; 唯一的資料
6efff4  mov  dword ptr [ebp-0x2224], 0
6efffe  mov  dword ptr [ebp-0x2220], 0
6f0008  mov  dword ptr [ebp-0x4228], 0
6f0012  lea  ecx, [ebp-0x4224]
6f0018  mov  dword ptr [ebp-0x422C], ecx          ; 游標 = 起點
6f001e  push 4
6f0020  lea  edx, [ebp-0x20CC]                    ; &Src
6f0026  push edx
6f0027  mov  eax, [ebp-0x422C]
6f002d  push eax
6f002e  call memcpy                                ; 複製 4 bytes
6f0036  mov  ecx, [ebp-0x422C]
6f003c  add ecx, 4
6f003f  mov [ebp-0x422C], ecx                      ; 游標 += 4
6f0045  lea edx, [ebp-0x2224]
6f004b  push edx
6f004c  lea eax, [ebp-0x4224]
6f0052  push eax
6f0053  mov ecx, [ebp-0x422C]
6f0059  lea edx, [ebp-0x4224]
6f005f  sub ecx, edx                               ; len = 游標 - 起點 = 4
6f0061  push ecx
6f0062  push 0x1CF7
6f0067  call sub_C6E600
```

⇒ **payload 就是 4 bytes 的 `FF FF FF FF`**，別無他物。

---

## 10.4 順序

同一個函式裡，`sub_70F350`（第 9 章的玩家面板填充）出現在 6167 之前：

```c
sub_70F350((_DWORD **)v63);      // 先從本地記憶體填面板
...
v170 = sub_C6E600(6167, 0, v160);   // 再送 hello
...
v134 = sub_C6E600(7415, 4, &v131);  // 再送 enter
```

⇒ **客戶端不需要伺服器送 6011 就能顯示自己的名字/SP/BP**。
`sub_70F350` 完全從本地記憶體取資料。

這一點很重要：第 9 章推論「6011 填面板」是對的（6011 是**更新**面板），
但**初次顯示**靠的是本地資料。伺服器送 6011 的時機應該是「資料變更時」，
而不是「進大廳時」。

---

## 10.5 兩個 id 都沒有派發 case

```
6167   sub_6F4690: 無     sub_5ECE70: 無
7415   sub_6F4690: 無     sub_5ECE70: 無
```

⇒ 它們是**單向**的：客戶端送出去，從不期待回覆。
如果伺服器把它們回推給客戶端，會被**靜默丟棄**（跟 10007/10032 一樣）。

所以伺服器的正確行為是：

```python
handlers = {
    3005: handle_login,        # 帳密
    6167: handle_hello,        # 進大廳，不回應
    7415: handle_enter,        # 進大廳附帶資料，不回應
}
```

---

## 10.6 伺服器實作

`server/fssb/lobby_entry.py`：

| 名稱 | 值 |
|---|---|
| `ID_HELLO` | 6167 |
| `ID_ENTER` | 7415 |
| `HELLO_SIZE` | 0 |
| `ENTER_SIZE` | 4 |
| `ENTER_PAYLOAD` | `FF FF FF FF` |

`lobby/session.py` 的 `handle_hello` / `handle_enter` 只記錄、不回應，
並把狀態推進到 `IN_LOBBY`。

端到端測試（真實 socket）：

```
=== client enters the lobby: 6167 then 7415 ===
  6167 is empty                                    OK
  7415 carries 0xFFFFFFFF                          OK
  6167 has no dispatcher case                      OK
  7415 has no dispatcher case                      OK
  neither one gets a reply                         OK None
  the connection survived both                     OK
  state moved to IN_LOBBY                          OK 'IN_LOBBY'
  the 7415 payload was recorded                    OK Entry(enter=b'\xff\xff\xff\xff')
```

---

## 10.7 修正第 7 章的推論

第 7 章結論是「伺服器握手後不該送任何東西」。**這仍然對**，
但要補一句：

> 客戶端會**主動**送 6167 與 7415。伺服器要能接收。

也就是說完整的大廳握手是：

```
#10  ->  #11            (連線)
#12  ->                (確認)
                 <- 3005    (帳密)
       6011, 6077  ->      (玩家資料)
                 <- 6167    (我進大廳了)
                 <- 7415    (附帶資料)
```

伺服器在收到 6167 之後，可以開始送真正的大廳內容
（房間列表 3002、玩家列表……），因為那時客戶端已經在 `IN_LOBBY` 狀態。

**⇒ 這就是「何時可以開始推送」的答案。**

---

## 10.8 下一步

1. **6167 之後送什麼**：`in_lobby` 狀態下應該送 3002（房間列表，
   `sub_709E00`，第 8 章）。格式還沒展開。
2. 7415 的 `0xFFFFFFFF` 有沒有語意？（可能只是「無效 id」佔位）
3. 玩家列表（`CInterfaceLayer_UserList`，介面 28）的封包是哪個 id。
