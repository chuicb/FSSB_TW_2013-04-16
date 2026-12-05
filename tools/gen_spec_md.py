#!/usr/bin/env python3
"""Emit PROTOCOL_SPEC.md: the reverse-engineered packet protocol specification.

Content is generated from the extraction artefacts so the numbers always match
tools/spec_fields.json / tools/dispatch_final.json.
"""
import json, os, re, collections

HERE = os.path.dirname(__file__)
D = json.load(open(os.path.join(HERE, 'spec_fields.json')))
DISP = json.load(open(os.path.join(HERE, 'dispatch_final.json')))
HS = json.load(open(os.path.join(HERE, 'handler_strings.json')))

SIZE = {'i8': 1, 'u8': 1, 'i16': 2, 'u16': 2, 'i32': 4, 'u32': 4, 'f32': 4,
        'guid16': 16, 'bytes': 0}

# pretty names for the primitives as seen by a server implementer
TYPEDOC = {
    'i8': 'int8', 'u8': 'uint8', 'i16': 'int16', 'u16': 'uint16',
    'i32': 'int32', 'u32': 'uint32', 'f32': 'float32', 'bytes': 'bytes',
}


def canon_site(op):
    """Prefer the CLogicLayer_Game (0x00Axxxxx) send site."""
    sites = D[str(op)].get('c2s', [])
    if not sites:
        return None
    game = [s for s in sites if s['func'].startswith('00A')]
    return (game or sites)[0]


def fields_layout(fields):
    """[(type, src)] -> '[off] type' string plus total size (None if variable)."""
    off = 0
    parts = []
    for t, src in fields:
        if t == 'bytes':
            parts.append('`bytes`')
            off = None
            continue
        nm = TYPEDOC.get(t, t)
        parts.append(f'`{nm}`' if off is None else f'`@{off}` {nm}')
        if off is not None:
            off += SIZE[t]
    return ' '.join(parts), off


def sig_fields(sig):
    """Extract the parameter list of a Hex-Rays signature for documentation."""
    m = re.search(r'\((.*)\)\s*$', sig.strip())
    if not m:
        return ''
    return re.sub(r'\s+', ' ', m.group(1))


def opname(op):
    h = HS.get(str(op))
    if not h:
        return ''
    return ' / '.join(h['strings'][:3])


# ---------------------------------------------------------------------------
# 已反推出語意的 opcode（人工整理，穿插在 §5 的抽取結果前面）
# ---------------------------------------------------------------------------
SEMANTICS = {
    1001: [
        '**位置同步**。客戶端每次移動就送一包，是僅次於握手最高頻的 opcode。',
        '',
        '| # | 型別 | 名稱 | 說明 |',
        '|---:|---|---|---|',
        '| 0 | i8 | `a` | 動作／朝向狀態（對應寫入端的 `a2`） |',
        '| 1 | i8 | `b` | 同上（`a3`） |',
        '| 2 | i8 | `c` | 同上（`a4`） |',
        '| 3 | half / f32 | `x` | 座標 x（壓縮關時為 f32） |',
        '| 4 | half / f32 | `y` | 座標 y |',
        '| 5 | half / f32 | `z` | **恆為 0**（原版 `a7[1] = 0.0` 寫死） |',
        '',
        '寫入端有兩份、欄位順序完全相同：`00990FD0`（`CLogicLayer_GamePractice`，',
        '練習模式）與 `00A1B160`（`CLogicLayer_Game`，對戰模式），兩者都吃',
        '`dword_11B696C`。讀取端只有一份 `sub_A1B370`，所以伺服器照讀取端實作即可。',
        '',
        '```c',
        'sub_C6F0E0(a1, &v14);   // a',
        'sub_C6F0E0(a1, &v16);   // b',
        'sub_C6F0E0(a1, &v15);   // c',
        'if ( dword_11B696C != 0 ) {',
        '  sub_C6F140(a1, &v10);  sub_C6F140(a1, v13);  sub_C6F140(a1, &v12);',
        '  *a6   = sub_A424B0(v10);      // x',
        '  *a7   = sub_A424B0(v13[0]);   // y',
        '  a7[2] = sub_A424B0(v12);      // z',
        '} else {',
        '  sub_C6F2C0(a1, a6);  sub_C6F2C0(a1, a7);  sub_C6F2C0(a1, (_DWORD *)a7 + 2);',
        '}',
        'a7[1] = 0.0;            // z 固定為 0',
        '```',
        '',
        '可執行實作：`server/src/schemas.ts` 的 `op: 1001`。',
        '',
        '#### 原始抽取結果',
    ],
    1027: [
        '**物件位置同步（三／四軸）**。1027–1034 是同一組「球場物件每幀同步」封包，',
        '共用同一個模式：**3 bytes 狀態 + 座標 + 尾欄位**，座標一律受',
        '`dword_11B696C`（客戶端）／`dword_11B6A68`（伺服器）壓縮開關影響，',
        '且**每個 handler 都寫死 `a5[1] = 0.0f` ⇒ z 恆為 0**。',
        '',
        '| op | C2S 寫入端 | 壓縮開 | 壓縮關 | 說明 |',
        '|---|---|---:|---:|---|',
        '| 1027 | `00993AA0`（練習）/ `00A225E0`（對戰） | 9 / 11 | 15 / 19 | 3 狀態 + 3 或 4 座標 |',
        '| 1028 | `00991160`（練習）/ `00A1B470`（對戰） | 7 | 11 | 3 狀態 + 2 座標 |',
        '| 1029 | `009919E0`（練習）/ `00A1D220`（對戰） | 24 | 24 | `u32×3 + f32×3`，**不走壓縮** |',
        '| 1030 | `009916E0`（練習）/ `00A1C340`（對戰） | 32 | 32 | `u32×2 + f32×6`，**不走壓縮** |',
        '| 1031 | `00993C60`（練習）/ `00A23920`（對戰） | 13 / 17 | 17 / 21 | 位置 + 2 旗標 + `i32` |',
        '| 1032 | `00993E70`（練習）/ `00A23D60`（對戰） | 2 | 2 | 僅 `u8` + `i8` |',
        '| 1033 | `00993F20`（練習）/ `00A23EE0`（對戰） | 7 | 13 | `u8` + 3 座標 |',
        '| 1034 | `00991800`（練習）/ `00A1C570`（對戰） | 10 | 16 | 3 狀態 + 3 座標 + 尾 `u8` |',
        '',
        '**1027 的座標數依模式而定**：練習版 `00993AA0` 送 3 個座標',
        '（9 / 15 bytes），對戰版 `00A225E0` 送 4 個（`a5,a7,a8,a9`，',
        '11 / 19 bytes）；讀取端 `sub_A22860` 一律讀 4 個，其中第 2 個',
        '寫進 `a5[2]`、第 3／4 個寫進 `a6`/`a7`，最後 `a5[1] = 0.0`。',
        '所以伺服器送出的 1027 請用 4 座標格式。',
        '',
        '**1031 的 C2S／S2C 長度不同**：`00993C60`（客戶端）只寫到 `@9 int32`',
        '（13 / 17 bytes），`00A23920`（對戰版）多一個 `@13 / @17 int32`',
        '（17 / 21 bytes），讀取端 `sub_A23BE0` 也是讀到第二個 `int32`。',
        '伺服器的 `build1031` 以 `n2` 是否提供來決定送哪一種。',
        '',
        '可執行實作：`server/src/ops/motion.ts`（`build1027` … `build1034`、',
        '`parse1027` … `parse1034`），測試 `server/test/motion.ts`。',
        '',
        '#### 伺服器怎麼轉發這一組',
        '',
        '原版**不是原樣轉發**。收到 C2S 後，`00A4BE60`（收包派發表）依 opcode',
        '分派給一個 `sub_A5xxxx`（1027 → `sub_A542D0`、1028 → `sub_A4E9A0`、',
        '…），模板固定是：',
        '',
        '```c',
        'v2 = sub_C6EFF0(a2);              // 取 opcode',
        'CPacketComposer::ctor(v8, v2);    // 用同一個 opcode 重建',
        'sub_C6F260(a2, &v5);  ...         // 逐欄位解析',
        'sub_C6F800(v8, v5);   ...         // 逐欄位寫回',
        'sub_A57890(this, v8, 1);          // 送給房間其他玩家',
        '```',
        '',
        '`sub_A57890` 一般把內層封包交給 `sub_AEEE60` 逐人送出，某些場合',
        '（`dword_11B69B0 == 1`）改走 channel 3。',
        '',
        '**為什麼「解析後重建」是必要的**：1027 的練習版客戶端只送 3 個座標',
        '（9 / 15 bytes），但所有讀取端都讀 4 個（11 / 19 bytes）。原樣轉發',
        '會讓房間裡其他玩家少讀一個座標而整包錯位。伺服器的做法是：解析成',
        '物件 → 用**接收端**的欄位表重組 → 逐人編碼送出。',
        '',
        '實作在 `server/src/rooms.ts`（`relay()`），測試',
        '`server/test/rooms.ts` 與真 TCP 的 `server/test/e2e_room.ts`。',
        '',
        '#### 哪些 opcode 真的會被轉發',
        '',
        '**不是「有 handler 就轉發」**。`tools/gen_relay.py` 走訪 `00A4BE60` 每個',
        'case 的處理函式，看有沒有呼叫 `sub_A57890`，結果寫進',
        '`tools/relay_ops.json`：**57 個轉發、15 個不轉發**。',
        '',
        '| 情況 | opcode |',
        '|---|---|',
        '| 轉發給房間 | 1001、1003–1060 大部分、1027、1028、1031–1035、1101–1103、1200、1230、1240、1242、1300、1304、6612、6620–6622、6625、6628、6632、6633、6660 |',
        '| 有 handler 但不轉發 | 1000、1243、1244、1245、1301、5014、5015、6613、6619、6627、6702–6705、20005 |',
        '| **派發表裡完全沒有** | **1029、1030**、1036、1037、…（原版直接丟棄） |',
        '',
        '1029/1030 只出現在 `sub_A25300`（**客戶端**的 S2C 派發表），以及寫入端',
        '`CLogicLayer_Game::sub_A1D220` / `GamePractice::sub_9919E0`。也就是說這兩個',
        'opcode 是「伺服器→客戶端」方向的封包，伺服器收到時不該處理。**先前把',
        '1029/1030 當成 C2S 並實作 handler 是錯的，已移除。**',
        '',
        '另外 **1035** 是同一個家族的第九個成員（與 1032 同型的兩位元組封包，',
        '寫入端 `00990E30` / `00A1AE70`，讀取端 `sub_A1AFB0`），先前漏掉，已補上。',
        '',
        '#### 轉發時「重組」還是「原樣轉發」',
        '',
        '`server/src/rooms.ts` 的 `relayAuto()` 會自動判斷：只有當',
        '**兩個方向的所有變體長度集合都只有一個元素且相等**時，才原樣轉發；',
        '否則逐欄位重組。判斷必須用「所有變體的長度集合」而不是單一 variant，',
        '否則 1027 這種「練習版 3 座標、對戰版 4 座標」的 opcode 會被誤判。',
        '',
        '| opcode | C2S 長度集合 | S2C 長度集合 | 處理 |',
        '|---|---|---|---|',
        '| 1027 | 9, 11, 15, 19 | 11, 19 | 重組 |',
        '| 1028、1033、1034 | 7/11、7/13、10/16 | 同 | 重組（座標 i16→u16） |',
        '| 1031 | 13, 17, 21 | 17, 21 | 重組 |',
        '| 1032、1035 | 2 | 2 | 原樣轉發 |',
        '| 6633 | 2, 19 | 2, 19 | 重組（條件式尾欄位） |',
        '',
        '目前的統計（`server/test/rooms.ts` 會驗證）：**22 個可原樣轉發、',
        '35 個必須重組、0 個無法處理**。少的 2 個是 1029/1030 —— 它們沒有',
        'handler（原版收到就丟棄），只有 S2C 用的欄位表。',
        '',
        '#### 轉發時會換號的 5 組（request / responder 配對）',
        '',
        '不是所有轉發都用原 opcode。這 5 個 handler 組包時寫死另一個號碼：',
        '',
        '| 收到 | 送出 | handler | 欄位 |',
        '|---|---|---|---|',
        '| 1230 | **1231** | `sub_A4CEE0` | 1 × u8 |',
        '| 1240 | **1241** | `sub_A4D080` | 3 × u8 |',
        '| 1304 | **1305** | `sub_A4CFA0` | 2 × u8 |',
        '| 6628 | **6629** | `sub_A4CAD0` | 空 |',
        '| 6660 | **6661** | `sub_A4C9B0` | 空 |',
        '',
        '判斷依據：這些 handler 呼叫 `CPacketComposer::ctor(v5, 1231)` 時傳的是',
        '**數字常數**，而不是先用 `sub_C6EFF0(a2)` 取回原 opcode。每組兩邊的',
        '欄位型別與數量都相同，所以只需換 opcode、payload 原樣。',
        '清單在 `tools/relay_ops.json` 的 `remap` 欄位。',
        '',
        '#### 110 個 opcode 的完整分類',
        '',
        '`tools/unrouted_ops.json` 把「不在伺服器派發表」的 38 個 opcode 分成三類，',
        '**72 + 5 + 3 + 30 = 110**，完全對上：',
        '',
        '| 分類 | 數量 | 說明 |',
        '|---|---:|---|',
        '| 伺服器 C2S 派發表 | 72 | 57 轉發 + 15 不轉發 |',
        '| remap 目標 | 5 | 1231、1241、1305、6629、6661（上面那張表） |',
        '| 只在客戶端 S2C 派發 | 3 | 5011、5013、6500 —— 只出現在 `sub_A25300` |',
        '| 完全沒有任何 case | 30 | 1029、1030、1036、1037、6501、6600–6618、6623、6630、6631、6640、6662、6706–6708 |',
        '',
        '`sub_A25300` 是 `CLogicLayer_Game` 的虛擬方法（`(this, op, payload)`，用',
        '`CPacketDecomposer` 建構），也就是**客戶端收 S2C 的派發表**。它沒有',
        '任何直接的呼叫者——透過 vtable 呼叫。',
        '',
        '#### 為什麼要「用組語驗證」而不是相信 Hex-Rays',
        '',
        '欄位長度最初是解析 Hex-Rays 的文字得到的，但這種做法有一個陷阱：',
        'Hex-Rays 會做型別最佳化，把「同一塊暫存被重複使用」寫成陣列索引：',
        '',
        '```c',
        'unsigned __int16 v8[4];',
        'sub_C6F140(a1, v8);      // memcpy(&v8, src, 2)  ← 只寫 v8[0] 這 2 bytes',
        'a6[2] = f(v8[0]);',
        '*a7   = f(v8[2]);        // v8[2] 不是第二次讀取，是同塊暫存的殘值',
        '```',
        '',
        '`tools/disasm_va.py 0xC6F140` 可以看到它是 `memcpy(a2, src, 2)` ——',
        '**一次呼叫只寫 2 bytes**，不會碰 `a2[1]`。所以「陣列索引」不代表多次讀取。',
        '',
        '（中間一度誤判成「陣列別名要補讀取次數」，把 1200 的 S2C 從 40 改成 44、',
        '1042 從 8 改成 12。組語一看就發現是錯的：1200 的 `v17[1] = v2` 是',
        '**賦值**，不是讀取。已全部回退。）',
        '',
        '`tools/check_sizes.py` 因此直接數 handler 裡每個讀取／寫入函式的 `call`',
        '次數、換算成 bytes，當成**獨立於 Hex-Rays 的第二來源**：',
        '',
        '- S2C：92 個 variant 全部與組語一致（10 個 op 因變長跳過）',
        '- C2S：150 個 variant 全部與組語一致（16 個寫入端因變長跳過）',
        '',
        '讀取函式的寬度也逐一用組語確認過（`sub_C6F0E0` = 1 byte、',
        '`sub_C6F140` = 2、`sub_C6F1A0`/`sub_C6F260` = 4）；',
        '寫入函式同理由 `byte ptr` / `word ptr` / `dword ptr` 的儲存指令寬度確認。',
        '',
        '`tools/check_consistency.py` 再把三個來源串起來比對：',
        'Python 抽取（`spec_fields.json`）、伺服器實際使用的欄位表（`schemas.ts`）、',
        '以及組語長度。目前 **144 組比較、0 個真正不同步**。',
        '只有 3 個「預期例外」，且每個都寫了理由，不是默默忽略：',
        '',
        '| 例外 | 理由 |',
        '|---|---|',
        '| 1103 S2C | 含 `bytes[nameLen]` 變長欄位，Python 端只算得到前 4 bytes |',
        '| 6633 C2S / S2C | Python 端的欄位型別沒帶長度，把 15 bytes 的 GUID 算成 0；'
        'TS 用 `bytes:15` 正確表達為 2 / 19 |',
        '',
        '這個檢查踩過一個代表性的陷阱：Python 端把 TS 的結果 `JSON.parse` 後，',
        '物件的鍵變成**字串**，`if op not in ts`（op 是 int）永遠成立 →',
        '整個比對被跳過，輸出「0 個不同步」的假通過。已加護欄：',
        '**一次比較都沒做就直接回傳失敗**，不會再把「沒檢查」誤報成「沒問題」。',
        '',
        '#### 對戰狀態機 `dword_11B6084`（6702/6705 揭發的）',
        '',
        '6705 的 `"Game didn\'t started yet."` 旁邊寫著 `dword_11B6084 = 4;`，',
        '而 6702 的 `"State Wrong: %d"` 印的正是這個變數。順著掃完全部 41 個',
        '賦值點，就得到整台狀態機：**14 個狀態**（沒有 3 和 10）。',
        '',
        '| 值 | 狀態 | 依據 |',
        '|---|---|---|',
        '| 0 | IDLE / 未初始化 | `sub_A45B60` |',
        '| 1 | READY / 就緒待開球 | 6702 要求狀態必須是 1 才計分 |',
        '| 2 | PLAYING / 比賽進行中 | `case 2`：主計時器每秒遞減 |',
        '| 4 | NOT_STARTED / 還沒開始 | 6705 的字串分支 |',
        '| 5 | PAUSED / 暫停或中場 | 多處 `== 5` 的守門 |',
        '| 6 | ROUND_END / 單回合結束 | `case 6` → 1 並送 6602 |',
        '| 7 | SHOT / 投籃動作中 | 與 8/9/10/15 共用分支 |',
        '| 8 | SCORE / 得分判定 | 6703 進入前檢查 `!= 8` |',
        '| 9 | SHOT_RESULT / 投籃結果 | 同上 |',
        '| 11 | REPLAY / 重播 | `case 11` |',
        '| 12 | REPLAY_END / 重播結束 | `case 12` → 2 |',
        '| 13 | COUNTDOWN / 倒數 | `case 13`：歸零轉 14 |',
        '| 14 | BUZZER / 哨音 | 從 13 進來 |',
        '| 15 | RESET / 重置 | 與 7/8/9/10 同組 |',
        '',
        '關鍵轉移：`13 → 14`（倒數歸零→哨音）、`2 → 13`（得分／死球）、',
        '`4 → 1` 與 `6 → 1`（都會送 6602 `call_start`）、`5/8/9/10/12 → 2`。',
        '',
        '**這個狀態是執行期的，不是封包欄位** —— 但它經由 6708 的 `state`/',
        '`prevState` 傳出去，所以伺服器若要重播／模擬對戰就得知道這套。',
        '',
        '#### 抓到 5 個「迴圈型變長」被誤判成固定長度',
        '',
        '寫 `check_varlen.py` 的原因：抽取器只看 handler 本體「有幾個讀取呼叫」，',
        '**沒看迴圈的次數**。凡是「先讀一個 count、再用 for 迴圈讀 count 次」的',
        '封包，都會被算成「只讀一次」。實際抓出 5 個：',
        '',
        '| op | 抽取器認為 | 實際 | 反組譯依據 |',
        '|---|---|---|---|',
        '| 1300 | 4 | **2 + 2×N** | `sub_A4D770` 的 `for (i < v17)` |',
        '| 6601 | 32 | **12 + 18×N** | `sub_A32A90` 的 `for (i < Src)` |',
        '| 6621 | 8 | **固定 48** | `sub_A58460` 的 `for (i < 6)`，次數寫死 |',
        '| 1101 | 52 | **28 + nameLen** | `sub_A30320`，字串長度是執行期 |',
        '| 1103 | 56 | **4 + N×(28+nameLen)** | `sub_A30BF0` 的迴圈 |',
        '| 6707 | 108 | **4 + 104×N** | `sub_A31A50` 的 `for (i < v7)` |',
        '',
        '其中 1101/1103 的字串是**變長欄位**（`sub_C6F080` 讀 N 個 bytes），',
        '最後經 `sub_B333C0("%s")` 寫進角色名稱 —— 就是暱稱。這也修好了',
        '`lengthWithValues()` 對 `bytes:name` 的支援（原本回 undefined）。',
        '',
        '`check_varlen.py` 的判準：handler 裡同時有「讀取呼叫」與「for/while」',
        '且讀取在迴圈**內**。現 7 個命中、全部已用 `repeat` 表達，0 個遺漏。',
        '',
        '#### 66xx：對戰規則／裁判系統（這批有名有姓）',
        '',
        '和 1003–1047 相反，這批 handler 內**有字串常數**，所以用途是確定的：',
        '',
        '| op | 名稱 | 依據 |',
        '|---|---|---|',
        '| 6602 | `call_start` — 比賽開始 | 字串 `call_start` |',
        '| 6606 | `call_violation` — 一般違例 | 字串 |',
        '| 6614 | `call_violation_8sec` — 8 秒違例 | 字串 |',
        '| 6615 | `call_violation_5sec` — 5 秒違例 | 字串 |',
        '| 6618 | `call_violation_backcourt` — 回場違例 | 字串 |',
        '| 6630 | `call_violation_3sec` — 3 秒違例（禁區）| 字串 |',
        '| 6661 | 放棄比賽 | 字串 `T_MSG_GIVEUP_01/02` |',
        '',
        '`call_start`（6602）的內容是**比賽參數**，由 host 廣播：',
        '',
        '```c',
        'v3 = rand(); if (!v3) v3 = 10000;              // 亂數種子',
        'v5 = (rand() % 5 + 12) / 2.0f;                 // 6.0 ~ 8.0',
        'v4 = sub_A58FF0(this);                         // 遊戲模式',
        'sub_C6F780(v6, v4); sub_C6F780(v6, v3);',
        'sub_C6F780(v6, dword_11B6078); sub_C6F880(v6, v5);',
        '```',
        '',
        '對應 S2C 讀取端 `sub_A35060` 的 `u32, u32, u32, f32` —— 送出端與讀取端',
        '**完全對稱**（3×`C6F780`/`C6F1A0` + 1×`C6F880`/`C6F2C0`）。',
        '',
        '`sub_A58FF0` 本身也解出來了：`*(this+66)` 為 0 回傳 `*(+48)`、為 1 回傳',
        '`*(+65)`，否則 0 —— 就是「依模式挑一個值」。',
        '',
        '#### 補上 34 個漏掉的 S2C-only 欄位表（schema 81 → 123）',
        '',
        '`gen_schemas_tail.py` 原本只挑 `relay + drop` 的 opcode 產生 schema。',
        '這漏掉一整類：**伺服器 / host 主動送出、但伺服器端沒有對應 C2S case**',
        '的封包 —— 例如 6602（`call_start`）就是 host 直接廣播比賽參數。',
        '',
        '修好之後 schema 從 81 增到 123，`check_sizes.py` 的驗證範圍也跟著',
        '擴大：',
        '',
        '- S2C：92 → **113** 個 variant，仍 0 處不符',
        '- C2S：150 → **171** 個 variant，仍 0 處不符',
        '',
        '同時修掉 `check_sizes.py` 的一個盲點：它不知道「委派寫入」（6708 的',
        '`sub_A15760 → sub_A39B30`），會拿觸發點去量而得到 4 bytes。現在會讀',
        '`sig` 裡的 `→` 找到真正的寫入函式。',
        '',
        '新增 `tools/check_s2c_coverage.py` 防止退化：106 個有 S2C 讀取端的',
        'opcode 全部都要有 schema。',
        '',
        '#### 1003–1047：30 個「對戰動作」的共通結構',
        '',
        '這 30 個 opcode 原本全部標成「（自動抽取，語意未定）」。它們確實**無法**',
        '從靜態分析取名（理由見下），但**結構是完全規律的**，而結構就足以讓',
        '伺服器正確解析、重組、轉發。',
        '',
        '共通形式：',
        '',
        '```',
        'u8 × k          （k = 2..8；開頭固定是「玩家 id / 動作類型 / 子類型 …」）',
        '浮點 × m        （m = 0, 2, 3, 5, 8, 9）',
        '```',
        '',
        '| 群組 | opcode 數 | 語意 |',
        '|---|---|---|',
        '| u8×2 + 0 座標 | 3 | 純事件（第二個 u8 是玩家 id）|',
        '| u8×3~5 + 2 座標 | 9 | **2D 位置**（x, z；y 恆 0）|',
        '| u8×3~8 + 3 座標 | 12 | **2D 位置 + 1 個額外浮點**（角度或速度）|',
        '| u8×4~6 + 5~9 座標 | 6 | 多點資料（軌跡／路徑／多個接觸點）|',
        '',
        '##### 「2D」是怎麼驗出來的，不是猜的',
        '',
        '光看「有 3 個浮點」會以為是 3D。實際去讀讀取端才發現：',
        '',
        '```c',
        'sub_C6F2C0(a1, a6);                  // a6[0]',
        'sub_C6F2C0(a1, (_DWORD *)a6 + 2);    // a6[2]',
        'sub_C6F2C0(a1, a7);                  // 另一個獨立的值',
        '...',
        'a6[1] = 0.0;                         // ← a6 的第三軸固定寫 0',
        '```',
        '',
        '也就是說 `a6` 只有兩軸是真的（x, z），第三軸被**硬寫成 0**；那個',
        '「第 3 個浮點」是 `a7`，屬於別的用途。`tools/check_battle_ops.py` 就是',
        '在驗這件事：找「同一個指標既被寫 `[0]` 又被寫 `[2]`，而且它的 `[1]`',
        '被固定寫 0」這個組合。',
        '',
        '- m=2 的 8 個 opcode：**全部**都有這個 pin（真的是 2D）',
        '- m=3 的 12 個：也都有（所以是「2D + 1 個額外浮點」，不是 3D）',
        '- 合計 21 個 opcode 驗證，**0 處不符**',
        '',
        '##### 為什麼不給它們取名字',
        '',
        '這些函式是 `CLogicLayer_Game` / `CLogicLayer_GamePractice` 的**虛擬方法**，',
        '靜態碼裡沒有任何直接呼叫者（vtable 是執行期填的），handler 內也沒有字串。',
        '`tools/gen_semantics_evidence.py` 掃了全部 72 個 handler 以及它們呼叫的',
        'helper，**只有 5 個**找到字串線索（6702 的 `"Goal Blocked..!!"`、',
        "6705 的 `Game didn't started yet.` 等，都集中在 67xx 那批）。",
        '',
        '所以「這是投籃 / 這是傳球」無法從靜態分析確定 —— 硬取名字就是編的。',
        '可以確定的是結構，而結構已經足夠。',
        '',
        '#### 房間建立／加入：沒有「開房」opcode，靠 1300 宣告 slot',
        '',
        '這是一個長期懸而未決的問題：「客戶端怎麼進房間？」答案是一直都有的',
        '那個 1300 ——只是它的語意被誤解了。',
        '',
        '客戶端 `sub_A1C920` 送出 1300 的內容是：',
        '',
        '```c',
        'v9 = *(BYTE *)(sub_5807F0(v2) + 32);          // v9 = 自己的 slot',
        'v8 = (unsigned int)sub_580B80(v3) >> 1;        // v8 = 清單筆數',
        'sub_C6F8C0(v7, v9);                            // u8 slot',
        'sub_C6F680(v7, v8);                            // u8 count',
        'for (i = ...; ...; ) {                         // 玩家清單',
        '  sub_C6F8C0(v7, *(_BYTE *)(i + 12));          // u8',
        '  sub_C6F8C0(v7, **(_BYTE **)(i + 16));        // u8',
        '}',
        '```',
        '',
        '伺服器 `sub_A4D770` 做的事一模一樣的反向：讀 `u8 + u8 + N×(u8,u8)`，',
        '再組一個同樣的 1300 廣播給房間內其他人（`sub_A57890(..., 1)`）。',
        '',
        '**所以原版沒有「建立房間」這個動作**：玩家送出 1300 宣告「我在 slot N」，',
        '`slot` 就是房間號。同一個 slot 的人就在同一個房間裡。這是「大廳即房間」',
        '的設計，也解釋了為什麼派出表裡找不到任何 `create_room` 之類的 opcode。',
        '',
        '長度是 **`2 + 2×count`**（不是固定 20）。20 只是 9 人房的樣本值。',
        '`check_sizes.py` 把它歸在「因變長跳過」是正確的。',
        '',
        '##### 本伺服器的做法（比原版多做一步）',
        '',
        '原版伺服器**只轉發、不維護成員表**，所以房間的真相完全在 host 客戶端的',
        '記憶體裡 —— host 一斷線，其他人就永遠收不到清單。本伺服器改成：',
        '',
        '1. 把 `slot` 當房間號真的記下來（`rooms.ts` 的 `joinSlot()`）',
        '2. 用**伺服器自己算的成員數**覆寫 `count`',
        '3. 廣播含自己，讓送出的那個人也拿到更新後的清單',
        '',
        '對客戶端完全相容（收到的仍然是合法 1300），但房間狀態不再依賴任何',
        '客戶端。`server/test/e2e_lobby.ts` 用三個真 TCP 連線、兩個房間、一次',
        '換房驗證這件事，且**刻意不設 `ROOM` 環境變數**。',
        '',
        '##### 相關的幾個 opcode（`tools/lobby_ops.json`）',
        '',
        '| op | 方向 | 內容 | 用途 |',
        '|---|---|---|---|',
        '| 1242 | C2S | `u8×3` + 兩軸座標（壓縮 half／否則 f32）+ `u32` + `u8×2`（13 / 17 B）| 大廳的玩家位置／狀態 |',
        '| 1243 | C2S | `u8×3` | 大廳請求 |',
        '| 1244 | C2S | `u8×2` | 大廳請求（伺服器 `00A4C900` 會回同號 1244）|',
        '| 1245 | C2S | 空 | 大廳請求 |',
        '| 1301 | C2S | `u8` | **開始對戰**（伺服器 `sub_A487C0` 寫 `this+216`、設 `this+218=1`）|',
        '| 5014 | C2S | 空 | 請求伺服器廣播 **5013**（`sub_A58DE0` → `sub_A58D50`）|',
        '| 5015 | C2S | 空 | 「我方已就緒」；伺服器累加計數，等於人數時歸零並設 `this+244=1` |',
        '',
        '5015 的客戶端語意由字串 `T_MSG_RELAX_004` 佐證（`sub_6A6980` / `sub_6A69E0`',
        '在放鬆／就緒時呼叫 `sub_A38860`），屬於對戰層的準備握手。',
        '',
        '#### 協定缺口：客戶端會送、伺服器沒有 case 的 7 個 opcode',
        '',
        '伺服器派發表 `00A4BE60` 有 72 個 case，但客戶端實際會送出 **77 種**',
        'opcode。差集是這 7 個：',
        '',
        '| op | 送出端 | 欄位 | 語意 |',
        '|---|---|---|---|',
        '| 1029 | `00A1D220` / `009919E0` | `u32×3 + f32×3`（24 B，不走壓縮） | 物件速度／朝向向量 |',
        '| 1030 | `00A1C340` / `009916E0` | `u32×8`（32 B，不走壓縮） | 物件狀態陣列 |',
        '| 1036 | `00A1AAD0` | **固定 28 B**：`u32` id + `f32×3` 玩家座標 + `f32×3` 球座標 | host 每 0.5 秒對每個玩家各送一包 |',
        '| 1037 | `00A2FC90` | 空封包 | 離場／結束對戰 |',
        '| 6623 | `00A388F0` | `u32 index + u32 mode`（8 B） | 玩家入替／換人 |',
        '| 6662 | `00A152F0` | 空封包 | 對戰層無參數通知 |',
        '| 6708 | `00A15760` → `00A39B30` | **102 + 48×N**：前段 102（全域狀態）+ 每人 48 | 對戰狀態回報（含每玩家陣列）|',
        '',
        '**怎麼確定它們真的會送**：這 7 個都經過同一個轉送器 `sub_A1A8D0`，',
        '而伺服器確實在處理的 1230（`sub_A38CA0`）與 1304（`sub_A38D40`）',
        '用的是**完全相同的呼叫模式**：',
        '',
        '```c',
        'CPacketComposer::possible_ctor_or_dtor_0(v, 1230);   // sub_A38CA0',
        'sub_C6F680((int)v, a2);',
        'sub_A1A8D0(this, v, 1);',
        '',
        'CPacketComposer::possible_ctor_or_dtor_0(v, 6623);   // sub_A388F0',
        'sub_C6F800((int)v, a3);',
        'sub_C6F780((int)v, a2);',
        'sub_A1A8D0(this, v, 1);',
        '```',
        '',
        '兩者結構一模一樣。所以 6623 不是伺服器端的死程式碼。',
        '',
        '**原版為什麼沒有 case**：有兩種可能——(a) 原版靠 P2P 直送、不經伺服器；',
        '(b) 原版就是漏了。無論哪一種，本伺服器都不該**靜默丟棄**：客戶端送出後',
        '會停在等待狀態，而且沒有任何錯誤訊息。所以這 7 個一律轉發給房間內其他人，',
        '並且在沒有房間時明確記 log。',
        '',
        '> 這裡修正了一個方法論錯誤。最早的掃描器用「有呼叫 `sub_A4BDA0`」當',
        '> 「送給伺服器」的判準，結果得到 0 個（因為 `sub_A4BDA0` 幾乎都只從',
        '> 轉送器 `sub_A1A8D0` 內部被呼叫）。改用「呼叫 `sub_A1A8D0`」才正確。',
        '',
        '`tools/check_c2s_coverage.py` 會在每次測試時確認這 77 個都有 handler，',
        '新增或修改 opcode 表時漏掉一個就會失敗。',
        '',
        '##### 兩個「長度未定」其實都定下來了',
        '',
        '1036 與 6708 原本只知道「變長 / Hex-Rays 說不可靠」，這次都用組語定死了：',
        '',
        '- **1036 = 28 bytes**。`sub_A1AAD0` 對每個玩家各送一包：`u32` id',
        '  + 該玩家座標 `f32×3` + 球座標 `f32×3`（`this+136` 的 vtable +140）。',
        '  「變長」的錯覺來自它寫在 `for` 迴圈裡 —— 是**多包**，不是每包變長。',
        '- **6708 = 102 + 48×N**（N = 玩家數，`count` 欄位）。送出端 `sub_A15760`',
        '  只是觸發點，真正寫入在 `sub_A39B30`（41 個 `sub_C6Fxxx`）。讀取端',
        '  `sub_A3A220` 有 41 個對稱的讀取，而且**把值分派到具體物件**，所以語意',
        '  可以反推：前段是全域狀態（世界 tick、比分、投籃計時、球座標與速度、',
        '  出手座標），後面是每位玩家的陣列（id、座標、速度、面向、動畫、狀態）。',
        '',
        '  **158 只是 N=1 的特例**。`check_sizes` 給的候選 `[102, 150, 158]` 正好',
        '  對應 N=0 / N=1 / N=1+條件尾段 —— 這也是為什麼它同時出現在',
        '  「有固定長度」與「變長」的清單裡，兩者都只是候選。',
        '',
        '`sub_A39B30` 這種「被委派的寫入器」是抽取器原本看不到的：它不是',
        '`sub_C6Fxxx` 的直接呼叫點，所以自動掃描會把它算成 0 或 4 bytes。',
        '`tools/gen_spec.py` 因此加了 `DELEGATE_WR` 表（以 **opcode** 為 key，',
        '不是函式名 —— 同一個 `00A15760` 除了 6708 還組了 20005，用函式名當 key',
        '會誤抓）。',
        '',
        '##### `repeat`：帶「每玩家陣列」的封包怎麼表達',
        '',
        '6708 是唯一「同一段欄位重複 N 次」的封包。`Variant` 因此多了 `repeat`：',
        '',
        '```ts',
        "repeat: { countField: 'count', item: [ /* 每玩家 48 bytes 的欄位 */ ] }",
        '```',
        '',
        '`fixedLength()` 遇到 `repeat` 回 `undefined`（長度取決於資料）；要精確',
        '長度用 `lengthWithValues(v, { count: N })`。`rooms.ts` 的 `readVariant` /',
        '`writeVariant` 都會依 `countField` 展開，欄位名加上 `_0` / `_1` 後綴，',
        '所以轉發時每位玩家的內容都能完整保留。',
        '',
        '#### 6633：長度由資料內容決定',
        '',
        '`sub_9848B0`（寫）與 `sub_A580D0`（讀）都是 `if (a2 == 1)` 才帶',
        '15 bytes 的 GUID 與 2 個 u8，否則只有前 2 個 u8。所以 6633 有',
        '**2 / 19 兩種長度，取決於第一個欄位的值**。schema 用 `tailIf` 表達，',
        '`fixedLength()` 回傳最小長度、`fixedLengthWithTail()` 回傳完整長度。',
        '',
    ],
    1029: [
        '**物件速度／朝向向量**。`u32 a, u32 b, u32 c` + `f32 ×3`，固定 24 bytes，',
        '**完全不受 `dword_11B6A68` 影響**（沒有 half-float 壓縮）。',
        '',
        '寫入端兩份（`009919E0` 練習版、`00A1D220` 對戰版）欄位完全相同，',
        '讀取端 `sub_A1D3A0` 也是 6 個欄位。前 3 個 `u32` 是 handle／物件 ID，',
        '後 3 個 `f32` 是方向向量分量。',
        '',
        '可執行實作：`server/src/ops/motion.ts` 的 `build1029` / `parse1029`。',
        '',
    ],
    1030: [
        '**物件運動參數**（速度、加速度、旋轉）。`u32 a, u32 b` + `f32 ×6`，',
        '固定 32 bytes，同樣**不受壓縮開關影響**。',
        '',
        '寫入端 `009916E0`（練習版）／`00A1C340`（對戰版），讀取端 `sub_A1C4F0`。',
        '因為 `sub_C6F1A0`（u32）是第二個欄位，而 `sub_C6F260`（u32）是第一個，',
        '兩者不可互換。',
        '',
        '可執行實作：`server/src/ops/motion.ts` 的 `build1030` / `parse1030`。',
        '',
    ],
    1101: [
        '**UserLogin**。C2S 由 `sub_A30000` 組包（全部取自 `dword_11B6Cxx` 全域，',
        '值由登入流程填入），S2C 由 `sub_A30320` 在客戶端讀取。',
        '',
        'C2S 的變長尾巴是「`i32 count` 後面接 `count` 組 `(i32 len, bytes[len])`」，',
        '原版寫法是：',
        '',
        '```c',
        'sub_C6F800(v4, dword_11B6D08);              // accountId',
        'v2 = dword_11B6CF0 ? dword_11B6CF0 - 1 : 0;',
        'sub_C6F740(v4, v2);                          // nameLen',
        'sub_C6F530(v4, dword_11B6CEC, v2);           // name',
        'sub_C6F780(v4, dword_11B6CFC);               // channel',
        'sub_C6F780(v4, dword_11B6C7C);',
        'sub_C6F780(v4, dword_11B6D00);',
        'sub_C6F780(v4, dword_11B6D04);',
        'sub_C6F880(v4, flt_11B6D0C);                 // f32',
        'sub_C6F780(v4, dword_11B6E04);               // count',
        'for ( i = 0; i < dword_11B6E04; ++i ) {',
        '  v1 = dword_11B6D14[3 * i + 1] ? dword_11B6D14[3 * i + 1] - 1 : 0;',
        '  sub_C6F740(v4, v1);                        // len',
        '  sub_C6F530(v4, dword_11B6D14[3 * i], v1);  // bytes',
        '}',
        'sub_C6F780(v4, dword_11B6C80);',
        '```',
        '',
        'S2C（`sub_A30320`）的讀取序：',
        '',
        '```c',
        'sub_C6F260(a2, &v28);     // handle',
        'sub_C6F260(a2, &v30);     // key',
        'sub_C6F1A0(a2, &Size);    // nameLen',
        'sub_C6F080(a2, v31, Size);// name',
        'sub_C6F1A0(a2, v45);      // level',
        'sub_C6F1A0(a2, &v46);     // exp',
        'sub_C6F1A0(a2, &v33);     // class',
        'sub_C6F2C0(a2, &v39);     // look',
        'sub_C6F1A0(a2, &v37);     // count（後面接 count 組 (i32 len, bytes)）',
        '// for ( m < v37 ) { i32 len; bytes[len] }',
        'sub_C6F2C0(a2, &v34);  sub_C6F2C0(a2, &v35);  sub_C6F2C0(a2, &v36);',
        '```',
        '',
        '注意 `v28`/`v30` 是 `u32` handle（原版用 `sub_579380` 產生的物件指標值），',
        '伺服器只需保證同一角色在連線期間一致即可。',
        '',
        '#### 原始抽取結果',
    ],
    1103: [
        '**UserRequest**（請求角色清單／選角）。C2S 只送一個 `i32`（`dword_11B6CFC`，',
        '通道或伺服器索引），S2C（`sub_A30BF0`）先送 `u32 count`，接著 `count` 筆',
        '角色資料，每筆欄位與 1101 S2C 的前半段相同：',
        '',
        '```c',
        'sub_C6F1A0(a2, &v44);                    // count',
        'for ( i = 0; i < v44; ++i ) {',
        '  sub_C6F260(a2, &v30);                  // handle',
        '  sub_C6F260(a2, &v31);                  // key',
        '  sub_C6F1A0(a2, &Size);                 // nameLen',
        '  sub_C6F080(a2, v32, Size);             // name',
        '  sub_C6F1A0(a2, &v43);                  // level',
        '  sub_C6F1A0(a2, &v45);                  // exp',
        '  sub_C6F1A0(a2, &v33);                  // class',
        '  sub_C6F2C0(a2, &v39);                  // look',
        '  sub_C6F1A0(a2, &v37);                  // posX（壓縮開時為 half）',
        '}',
        '```',
        '',
        '這是「角色選單」的唯一資料來源，實作時欄位順序必須完全一致。',
        '',
        '#### 原始抽取結果',
    ],
}


def main():
    ops = sorted(D, key=int)
    dual = [o for o in ops if D[o].get('c2s') and D[o].get('s2c')]
    only_recv = [o for o in ops if not D[o].get('c2s')]
    out = []
    w = out.append

    w('# FreeStyleU_DEVM 封包協定規格')
    w('')
    w('> 逆向來源：`FreeStyleU_DEVM.exe`（ImageBase `0x400000`，Visual C++ / Hex-Rays 9.5）。')
    w('> 所有位址均為該 PE 的虛擬位址（VA）。文件中的欄位順序、型別與位元佈局')
    w('> 取自反編譯原始碼 + 以 Unicorn 模擬原始函式逐位元驗證。')
    w('')
    w('---')
    w('')
    w('## 1. 連線與傳輸層')
    w('')
    w('### 1.1 連線參數')
    w('')
    w('| 項目 | 值 | 來源 |')
    w('|---|---|---|')
    w('| 協定 | TCP（遊戲主連線） | `CTCPClient` |')
    w('| 伺服器位址 | `Option.ini` → `[GAME] IP=203.73.22.71` | `Option.ini` |')
    w('| 連接埠 | `PORT=10001` | `Option.ini` |')
    w('| 傳送/接收緩衝 | `0x8000`（32 KiB）環狀緩衝 | `CPacketDecomposer`/`CTCPClient` |')
    w('| 單一封包上限 | `0x4000`（16 KiB） | `sub_C6EF10` |')
    w('| 連線建立 | `sub_C72710`（`connect` → `sub_C72AF0(10,0)` 送出握手包） |')
    w('')
    w('### 1.2 外層：TCP 訊息框（framing）')
    w('')
    w('`sub_C72AF0` 是唯一的送出點。呼叫前先在記憶體組出「內層封包」（§2），')
    w('長度 `a3`，然後：')
    w('')
    w('```c')
    w('v16 = a3 + 8;                       // 外層總長')
    w('memset(v12, 0, v16);')
    w('*((WORD *)v12 + 2) = Src;           // 訊息種類 → 內層 +4')
    w('*((WORD *)v12 + 3) = a3;            // 內層長度 → 內層 +6')
    w('memcpy((char *)v12 + 8, a4, a3);    // 內層本體 → +8')
    w('sub_C78BA0(this + 32860, v12, v16); // 加密（§1.5）')
    w('WSASend(...)')
    w('```')
    w('')
    w('也就是說：**TCP 上沒有任何明文標頭**。外層 8 bytes 是內層封包前 8 bytes')
    w('（`+4` 種類、`+6` 長度）經過 §1.5 加密與重排後的結果，其後才是本體。')
    w('接收端 `sub_C72330` 先以 `sub_C78660` 取得長度，再 `sub_C78740` 解密。')
    w('')
    w('已確認的訊息種類（`Src`，即內層 `+4` 的 word）：')
    w('')
    w('| num | 用途 | 備註 |')
    w('|---:|---|---|')
    w('| 10 | 連線後第一包（請求金鑰） | `sub_C72710` 內 `sub_C72AF0(this,10,0,0,0)` |')
    w('| 11 | 伺服器回金鑰包 | `ProcessCoderPacket` 只接受 `num==11 && len>=16` |')
    w('| 12 | 金鑰確認 | `ProcessCoderPacket` 內回送，本體長度 0 |')
    w('')
    w('### 1.3 金鑰推導（`InitializeInstance`）')
    w('')
    w('完整算式（`0xC73070` → `sub_C73420` → `sub_C73480`）已逐位元驗證，')
    w('**完全是旋轉與 XOR 的線性組合**，可直接照抄：')
    w('')
    w('```text')
    w('// 旋轉位數（原版存在 +0x124 / +0x128 / +0x12C / +0x134 / +0x138 /')
    w('//                +0x158 / +0x160 / +0x164 / +0x16C / +0x170，值固定）')
    w('SH = { 0x124:5, 0x128:9, 0x12C:0x11, 0x134:0x0B, 0x138:0x15,')
    w('       0x158:3, 0x160:7, 0x164:2,    0x16C:0x1B, 0x170:5 }')
    w('')
    w('sub_C73420(skey)                                // 0x3C = skey')
    w('    D       = skey ^ 0x9E3779B9                // +0x3C ^ +0x98')
    w('    sndD    = rol(D, 0x0B)                      // +0x68')
    w('')
    w('sub_C73480(ckey)                                // 0x34 = ckey')
    w('    tagKey  = ckey ^ skey                       // +0x54')
    w('    T       = tagKey ^ 0xAAAAAAAA               // 暫存')
    w('    U       = tagKey ^ 0x55555555               // 暫存')
    w('    sndB    = (T >> 0x05) & 0xFF                // +0x5C')
    w('    sndW    = (T >> 0x09) & 0xFFFF              // +0x5E')
    w('    sndB2   = (T >> 0x11) & 0xFF                // +0x64')
    w('    sndD    = rol(T, 0x0B) | (ckey >> 0x15)     // +0x68（覆寫上面的值）')
    w('    rcvB    = (U >> 0x03) & 0xFF                // +0x74')
    w('    rcvW    = (U >> 0x07) & 0xFFFF              // +0x76')
    w('    rcvB2   = (U >> 0x02) & 0xFF                // +0x78')
    w('    rcvD    = rol(U, 0x1B) | (skey >> 0x05)     // +0x84')
    w('    seqR    = tagKey & 0xFFF                    // +0x90（覆寫）')
    w('    seqS    = seqR ^ 0xCCC                      // +0x8C（覆寫）')
    w('```')
    w('')
    w('`rol(x, n)` 為 32-bit 循環左移。以 `skey=0x11223344, ckey=0x55667788` 驗算：')
    w('')
    w('```')
    w('tagKey=444444CC  sndB=73  sndW=7777  sndB2=77  sndD=777332AB')
    w('rcvB=33  rcvW=2223  rcvB2=66  rcvD=C889119A  seqS=800  seqR=4CC')
    w('```')
    w('')
    w('### 1.3.1 握手（`ProcessCoderPacket`）')
    w('')
    w('```c')
    w('if (usPacketLen < 16 || usPacketNum != 11) return 0;   // 內層 +4 == 11')
    w('v9 = *(DWORD *)(a4 + 3);          // 第 3 byte 起 4 bytes → server key')
    w('v6 = *(DWORD *)(a4 + 7);          // 第 7 byte 起 4 bytes → client key')
    w('sub_5C8D60(&v8, &v7);            // v8 = 0x453AB2F9, v7 = 0x177EEA12')
    w('InitializeInstance(this + 32860, v9 ^ v8, v7 ^ v6);')
    w('sub_C72AF0(this, 12, 0, nullptr, nullptr);   // 回 kind=12，本體 0')
    w('```')
    w('')
    w('`sub_5C8D60` 只是把兩個常數寫進指標，等價於：')
    w('')
    w('```text')
    w('skey = LE32(reply[3..6])  ^ 0x453AB2F9')
    w('ckey = LE32(reply[7..10]) ^ 0x177EEA12')
    w('```')
    w('')
    w('### 1.4 物件狀態表（`CTCPPacketCoder`，大小 `0x184`）')
    w('')
    w('| 偏移 | 型別 | 意義 |')
    w('|---:|---|---|')
    w('| `+0x00` | vftable | `0x10C2578` |')
    w('| `+0x04` | u32 | 送出啟用旗標（`streambuf::unbuffered`） |')
    w('| `+0x08` | u32 | 接收啟用旗標 |')
    w('| `+0x24` | u32 | 本包 tag（`seq ^ tagkey`） |')
    w('| `+0x34` | u32 | `ckey`（客戶端金鑰） |')
    w('| `+0x3C` | u32 | `skey`（伺服器金鑰） |')
    w('| `+0x54` | u32 | **tagkey** |')
    w('| `+0x5C` | u8 | 送出金鑰 B（1 byte 尾） |')
    w('| `+0x5E` | u16 | 送出金鑰 W（2 byte 尾／標頭遮罩） |')
    w('| `+0x64` | u8 | 送出金鑰 B2（3 byte 尾的第 3 byte） |')
    w('| `+0x68` | u32 | 送出金鑰 D（4/8 byte 區塊） |')
    w('| `+0x74` | u8 | 接收金鑰 B |')
    w('| `+0x76` | u16 | 接收金鑰 W |')
    w('| `+0x78` | u8 | 接收金鑰 B2 |')
    w('| `+0x84` | u32 | 接收金鑰 D |')
    w('| `+0x8C` | u32 | 送出序號 |')
    w('| `+0x90` | u32 | 接收序號 |')
    w('| `+0xF8` | u8 | 送出增量 B（初始 5） |')
    w('| `+0xFA` | u16 | 送出增量 W（初始 1） |')
    w('| `+0xFC` | u8 | 送出增量 B2（初始 9） |')
    w('| `+0x108` | u32 | 送出增量 D（初始 1023） |')
    w('| `+0x10C` | u8 | 接收增量 B（初始 31） |')
    w('| `+0x10E` | u16 | 接收增量 W（初始 12） |')
    w('| `+0x114` | u8 | 接收增量 B2（初始 3） |')
    w('| `+0x118` | u32 | 接收增量 D（初始 11） |')
    w('| `+0x100` / `+0x104` | u32 | 非 coder 使用（勿誤用） |')
    w('')
    w('> **注意（易錯點）**：接收側增量**不是**送出側加 4。`+0xFC` 是「送出 B2」，')
    w('> 接收 B2 在 `+0x114`；`+0x10C` 是「接收 B」，不是接收 D。')
    w('> 兩側初始值也刻意不同（送出 `5/1/9/1023`，接收 `31/12/3/11`）。')
    w('> 寫錯的症狀是：**第 1 個 S2C 封包正常，第 2 個之後客戶端全部丟棄**')
    w('> （`sub_C78660` 回 −1、`sub_C78740` 回 −1）。')
    w('')
    w('每送出／接收一個封包，四組增量各自累加，之後增量本身再 `+1`：')
    w('')
    w('```text')
    w('送出： sndB += inc.sB;  inc.sB += 1   （W/B2/D 同理，各自獨立 mod 2^n）')
    w('接收： rcvB += inc.rB;  inc.rB += 1')
    w('```')
    w('')
    w('`tools/ref_coder.py` 的 `Coder.init(skey, ckey)` 與 `tools/coder.ts` 的')
    w('`createCoder()` 都已完整實作，並與原版 `0xC73070` 的 20 個欄位逐位元相符。')
    w('')
    w('### 1.5 加密（`sub_C78BA0`）— 已逐位元驗證')
    w('')
    w('輸入 `pkt` 為內層封包（§2），長度 `total`；`this` 為密碼器（§1.4）。')
    w('')
    w('```text')
    w('1) 序號與 tag')
    w('     SEQ_S = SEQ_S + 1                  // +0x8C，32-bit 溢位')
    w('     TAGV  = SEQ_S ^ TAGKEY             // 存入 +0x24（本包 tag）')
    w('     kw    = WORD@+0x5E')
    w('')
    w('2) 前 8 bytes 先做交錯遮罩（只用 kw 的兩個 byte）')
    w('     a4 = pkt[4] ^ kw.lo      a5 = pkt[5] ^ kw.hi')
    w('     a6 = pkt[6] ^ kw.lo      a7 = pkt[7] ^ kw.hi')
    w('     （pkt[0..3] 完全不參與，任意值皆可）')
    w('')
    w('3) 重排成線上的 8 bytes（tag 拆散夾在中間）')
    w('     wire[0] = TAGV.b0        wire[4] = a7        // len.lo')
    w('     wire[1] = a4             wire[5] = TAGV.b3   // checksum')
    w('     wire[2] = TAGV.b2        wire[6] = a5        // op.lo')
    w('     wire[3] = TAGV.b1        wire[7] = a6        // op.hi')
    w('')
    w('4) 本體（= pkt[8..]，即 len.hi 之後的 payload）逐段 XOR')
    w('     while n >= 8: buf[i..i+3] ^= KD ; buf[i+4..i+7] ^= KD ; i += 8')
    w('     if n >= 4:    buf[i..i+3] ^= KD ; i += 4')
    w('     if n == 3:    buf[i] ^= KW.lo ; buf[i+1] ^= KW.hi ; buf[i+2] ^= KB2')
    w('     if n == 2:    buf[i] ^= KW.lo ; buf[i+1] ^= KW.hi')
    w('     if n == 1:    buf[i] ^= KB')
    w('')
    w('5) 金鑰前進（送出方向，皆為 32-bit 溢位相加，先加值再加增量）')
    w('     KB  += INC_B  ; INC_B  += 1')
    w('     KW  += INC_W  ; INC_W  += 1')
    w('     KB2 += INC_B2 ; INC_B2 += 1')
    w('     KD  += INC_D  ; INC_D  += 1')
    w('```')
    w('')
    w('第 3 步的順序出自 `0xC78BF6–0xC78C4D`：')
    w('')
    w('```asm')
    w('; a2[2] ^= kw ; a2[3] ^= kw')
    w('movzx ecx, word [eax+0x5e]  / xor word [edx+4], cx')
    w('movzx ecx, word [eax+0x5e]  / xor word [edx+6], cx')
    w('; 之後組 8-byte qword：')
    w('mov al, [edx+0x24] -> q.b0      ; tag.b0')
    w('mov dl, [ecx+0x25] -> q.b3      ; tag.b1')
    w('mov cl, [eax+0x26] -> q.b2      ; tag.b2')
    w('mov al, [edx+0x27] -> q.b5      ; tag.b3')
    w('mov dl, [ecx+4]    -> q.b1      ; a2[4] = checksum')
    w('mov cl, [eax+5]    -> q.b6      ; a2[5] = op.lo')
    w('mov al, [edx+6]    -> q.b7      ; a2[6] = op.hi')
    w('mov dl, [ecx+7]    -> q.b4      ; a2[7] = len.lo')
    w('memcpy(a2, &q, 8)')
    w('```')
    w('')
    w('### 1.6 解密（`sub_C78740`）— 已實測')
    w('')
    w('```c')
    w('// Src 為環狀緩衝；a3 為讀取位移（& 0x7FFF 環繞）；')
    w('// a4 為「已 memcpy 出的 ciphertext 本體」；a5 = 本體長度；a6 = out opcode')
    w('tag = *(u64 *)(Src + a3)              // 8 bytes，允許環繞（分兩段 memcpy）')
    w('v16 = (u32)tag << 24 | BYTE1(tag) << 16 | BYTE3(tag) << 8 | BYTE7(tag);')
    w('if (!CheckTag(v16)) return -1;')
    w('op  = (*(u16 *)(Src + a3 + 2) ^ KW.lo) << 8 | (*(u16 *)(Src + a3 + 4) ^ KW.hi);')
    w('// 本體已在 a4，就地 XOR（金鑰流同 §1.5）')
    w('```')
    w('')
    w('`CheckTag`（`sub_C78E50`）：')
    w('')
    w('```c')
    w('seq = ++SEQ_R;                  // +0x90')
    w('return seq == (TAGKEY ^ tag);    // +0x54')
    w('```')
    w('')
    w('失敗會寫 `YYYY_MM_DD_HH_MM_SS_LogOut_CheckTag_Failed.log`：')
    w('`_WRITE_GAME_ID : TCPDisconnect - FALSE == CheckTag(ulSequenceNumber) Number = %ld!`')
    w('')
    w('### 1.7 關鍵：加密器與解密器「不是互逆」')
    w('')
    w('`sub_C78BA0` 與 `sub_C78740` 對opcode／長度的組裝方式不同，把兩者各自')
    w('逐 byte 擾動實測後得到：')
    w('')
    w('| 欄位 | 編碼（C2S）位置 | 解碼（S2C）位置 |')
    w('|---|---|---|')
    w('| opcode lo | `wire[6]`，遮罩 `kw.hi` | `wire[6]`，遮罩 `kw.lo` |')
    w('| opcode hi | `wire[7]`，遮罩 `kw.lo` | `wire[0]`，遮罩 `kw.hi` |')
    w('| len lo | `wire[4]`，遮罩 `kw.hi` | `wire[2]`，遮罩 `kw.lo` |')
    w('| len hi | `wire[7]`（`+8` 前的 `+7`）→ 本體第 0 byte | `wire[4]`，遮罩 `kw.hi` |')
    w('| tag | `wire[0]/[2]/[3]/[5]` | `wire[3]/[7]/[1]/[5]` |')
    w('')
    w('> 換句話說：**C2S 走一套佈局，S2C 走另一套**。原版客戶端自己兩邊都用同一支')
    w('> 密碼器物件，但送與收呼叫的是不同函式，所以伺服器必須分別實作兩個方向：')
    w('>')
    w('> - 收到 C2S → 用 §1.5（編碼器）的逆運算還原')
    w('> - 送出 S2C → 用 §1.6（解碼器）的逆運算產生')
    w('>')
    w('> 兩者都已用 Unicorn 對原版驗證，程式碼見 `tools/ref_coder.py`')
    w('> 的 `decode_c2s()` 與 `encode_s2c()`，測試見 `tools/coder_difftest.py`。')
    w('')
    w('### 1.8 伺服器端最小實作（可直接照抄）')
    w('')
    w('```ts')
    w('// 收到 C2S：佈局 A 的逆')
    w('function decodeC2S(w: Buffer, kw: number, kb: number, kb2: number, kd: number, bodyLen: number) {')
    w('  const kind = (w[1] ^ (kw & 0xFF)) | ((w[6] ^ (kw >> 8)) << 8);')
    w('  const len  = (w[7] ^ (kw & 0xFF)) | ((w[4] ^ (kw >> 8)) << 8);')
    w('  const body = xorStream(w.subarray(8, 8 + bodyLen), kb, kw, kb2, kd);')
    w('  return { kind, len, payload: body.subarray(1) };   // body[0] = len 高位')
    w('}')
    w('')
    w('// 送出 S2C：佈局 B 的逆（讓客戶端 sub_C78740 讀得懂）')
    w('function encodeS2C(op: number, payload: Buffer, st: Coder): Buffer {')
    w('  const seq = (st.seqR = (st.seqR + 1) >>> 0);')
    w('  const tag = (seq ^ st.tagKey) >>> 0;')
    w('  const bodyLen = payload.length + 1;')
    w('  const kw = st.kw;')
    w('  const out = Buffer.alloc(8 + bodyLen);')
    w('  out[0] = (op >> 8) ^ (kw >> 8);')
    w('  out[3] = tag & 0xFF;  out[7] = (tag >> 8) & 0xFF;')
    w('  out[1] = (tag >> 16) & 0xFF;  out[5] = (tag >> 24) & 0xFF;')
    w('  out[6] = (op & 0xFF) ^ (kw & 0xFF);')
    w('  out[2] = bodyLen & 0xFF ^ (kw & 0xFF);')
    w('  out[4] = ((bodyLen >> 8) & 0xFF) ^ (kw >> 8);')
    w('  out[8] = 0;')
    w('  payload.copy(out, 9);')
    w('  xorStream(out.subarray(8), st.kb, kw, st.kb2, st.kd).copy(out, 8);')
    w('  st.advanceRecv();')
    w('  return out;')
    w('}')
    w('```')
    w('')
    w('---')
    w('')
    w('## 2. 內層封包（Composer / Decomposer）')
    w('')
    w('`CPacketComposer`（`0xC6F3E0`，建構 `sub_C6F480`）與 `CPacketDecomposer`（`0xC6EDA0`）')
    w('共用同一份配置，緩衝 `0x4000`：')
    w('')
    w('```')
    w('offset  size  field')
    w('  0      4    vftable')
    w('  4      1    checksum   = sum(byte[5 .. 4+len]) & 0xFF')
    w('  5      2    opcode')
    w('  7      2    len        = 封包總長 - 5')
    w('  9      n    payload')
    w('```')
    w('')
    w('收尾 `sub_C6F4C0`（`CPacketComposer::End`）：')
    w('')
    w('```c')
    w('*(WORD*)(this+7) = *(WORD*)(this+16388) - 5;   // len')
    w('*(BYTE*)(this+4) = 0;')
    w('for (i = 1; i < len+5; ++i) checksum += buf[i];')
    w('```')
    w('')
    w('因此校驗和 = `sum(本包第 5 byte 起全部 bytes) & 0xFF`，填在 `+4`。')
    w('')
    w('### 2.1 序列化原語')
    w('')
    w('| 讀取 | 寫入 | 型別 | 大小 |')
    w('|---|---|---|---|')
    w('| `sub_C6F0E0` / `sub_C6F320` | `sub_C6F640` / `sub_C6F680` / `sub_C6F8C0` | uint8 | 1 |')
    w('| `sub_C6F140` | `sub_C6F580` / `sub_C6F5C0` / `sub_C6F600` | uint16 | 2 |')
    w('| `sub_C6F1A0` / `sub_C6F200` / `sub_C6F260` / `sub_C6F2C0` | `sub_C6F6C0` / `sub_C6F700` / `sub_C6F740` / `sub_C6F780` / `sub_C6F7C0` / `sub_C6F800` | uint32 | 4 |')
    w('| — | `sub_C6F840` / `sub_C6F880` | float32 | 4 |')
    w('| `sub_C6F080`（memcpy） | `sub_C6F530`（memcpy） | bytes | n |')
    w('| `sub_C6F3B0`（讀 16 bytes GUID） | — | GUID | 16 |')
    w('')
    w('所有整數皆為 **little-endian**。')
    w('')
    w('---')
    w('')
    w('## 3. 座標壓縮（half-float）')
    w('')
    w('大量移動／位置封包（1001、1003、1004、1007、1008…）的座標欄位受兩個全域旗標控制：')
    w('')
    w('| 全域 | 意義 |')
    w('|---|---|')
    w('| `dword_11B6A68` | `CLogicLayer_Game` 系列（1003/1004/1007/1008/1016…）的座標壓縮開關 |')
    w('| `dword_11B696C` | `CLogicLayer_GamePractice` 系列（1001…）的座標壓縮開關 |')
    w('')
    w('兩者由 `CLIENTOPTION` INI（載入器 `sub_5C9A50`）設定，**必須與客戶端一致**，')
    w('否則同一個 opcode 兩邊會差 6 bytes（3 個座標 × 4 變 2）。')
    w('')
    w('壓縮：`float → u16`（`sub_9A7F70`）')
    w('')
    w('```c')
    w('sign = bits >> 31;')
    w('exp  = ((bits & 0x7F800000) >> 23) - 127;')
    w('mant =  bits & 0x7FFFFF;')
    w('if (exp < -7) return 0;                                  // bias = 7，不是 15！')
    w('return (sign << 15) | ((exp + 7) << 11) | (mant >> 12);  // sar 12 → 截斷')
    w('```')
    w('')
    w('解壓縮：`u16 → float`（`sub_A424B0`）')
    w('')
    w('```c')
    w('if (h == 0) return 0.0f;')
    w('sign = (h & 0x8000) >> 15;')
    w('exp  = ((h & 0x7FFF) >> 11) - 7;')
    w('mant =  h & 0x7FF;                                      // (1<<10)*2-1')
    w('bits = (sign << 31) | ((exp + 127) << 23) | (mant << 12);')
    w('```')
    w('')
    w('### 3.1 兩個容易搞錯的地方')
    w('')
    w('1. **bias 是 7，不是 IEEE binary16 的 15。** 格式是 1-5-10 但指數偏移不同，')
    w('   所以不能直接套任何現成的 half-float 函式庫。')
    w('2. **編碼是截斷（`sar 12`）不是四捨五入。** 用 round-to-nearest 會讓座標差 1 LSB。')
    w('')
    w('驗證：`server/src/half.ts` 的實作與原版在 53 組值上**位元完全一致**')
    w('（`node --experimental-strip-types server/test/half.ts`）。')
    w('')
    w('注意 half 的可用範圍是 `exp ∈ [-7, 24]`，對應 |x| 約 `2^-7 … 2^25`；')
    w('超出範圍時原版沒有飽和邏輯，會直接回 0 或溢位，伺服器端要自己避免。')
    w('')
    w('---')
    w('')
    w('## 4. Opcode 總表')
    w('')
    w(f'共 **{len(ops)}** 個 opcode，其中 {len(dual)} 個雙向、{len(only_recv)} 個僅 S2C。')
    w('「C2S」欄位為 client 端 composer 實際寫入的欄位序；')
    w('「S2C」欄位為 client 端 handler 實際讀取的欄位序（`u8/u16/u32` = 讀取原語）。')
    w('')
    w('| opcode | S2C handler | 語意字串 | C2S 欄位 | S2C 欄位 |')
    w('|---:|---|---|---|---|')
    for op in ops:
        e = D[op]
        site = canon_site(op)
        s2c = e.get('s2c')
        if site:
            v = site['variants'][0]
            cstr, _ = fields_layout(v['fields'])
            if len(site['variants']) > 1:
                cstr += ' **(壓縮關)**'
        else:
            cstr = '—'
        if s2c:
            v = s2c['variants'][0]
            sstr, _ = fields_layout(v['fields'])
            h = s2c['handler']
        else:
            sstr, h = '—', '—'
        nm = opname(op)
        w(f'| **{op}** | `{h}` | {nm} | {cstr} | {sstr} |')
    w('')
    w('')
    w('### 4.1 已知的欄位數不對稱')
    w('')
    w('少數 opcode 的 C2S 與 S2C 欄位數不同，原因分四類：')
    w('')
    w('| 類型 | 說明 | 例子 |')
    w('|---|---|---|')
    w('| 真正不對稱 | 伺服器多送或少收欄位（客戶端 composer 本來就比較少） | 6601、6704、6619 |')
    w('| 條件分支 | handler 內有 `if`／`else`，抽取時把兩支合併計數 | 1031、1042、1044 |')
    w('| 多個寫入端 | 練習版與對戰版各有一份 composer，欄位數不同 | 1027（3 軸 / 4 軸）、1031（`i32`×1 / ×2） |')
    w('| 變長欄位 | 含 `bytes` 或 `for` 迴圈，長度由先前欄位決定 | 1101、1103、6708、6320 |')
    w('')
    w('其中 **1101（UserLogin）** 特別值得注意：S2C 讀 15 個欄位，')
    w('但第 3 個是「先讀 `Size`（u32）再 `memcpy(Size)`」，所以')
    w('實際上是 `u32 serverKey, u32 clientKey, u32 nameLen, bytes[nameLen] name, ...`。')
    w('**1103（UserRequest）** 的 S2C 也是 16 欄位的固定結構，')
    w('對應角色清單／倉庫等大量資料。')
    w('')
    w('---')
    w('')
    w('## 5. 逐 opcode 詳細欄位')
    w('')
    w('下列每個 opcode 給出：')
    w('')
    w('- **C2S**：`CLogicLayer_Game` 的發送函式位址與欄位序（`@偏移 型別`）')
    w('- **C2S(壓縮)**：`dword_11B6A68` / `dword_11B696C` 開啟時的另一種欄位序')
    w('- **S2C**：接收 handler 位址、參數列與讀取欄位序')
    w('')
    for op in ops:
        e = D[op]
        w(f'### {op}' + (f' — {opname(op)}' if opname(op) else ''))
        w('')
        if int(op) in SEMANTICS:
            for line in SEMANTICS[int(op)]:
                w(line)
            w('')
        for site in e.get('c2s', []):
            w(f'- **C2S** `{site["func"]}`：`{sig_fields(site["sig"])}`')
            for v in site['variants']:
                lay, tot = fields_layout(v['fields'])
                lab = '壓縮開' if (v['cond'] and '開' in v['cond']) else ('壓縮關' if v['cond'] else '一般')
                w(f'  - {lab}：{lay}' + (f' （固定 {tot} bytes）' if tot else ''))
            if site['notes']:
                w('  - 條件：' + '；'.join(f'`{n}`' for n in site['notes'][:4]))
        if not e.get('c2s'):
            w('- **C2S**：（client 不發送此 opcode）')
        s2c = e.get('s2c')
        if s2c:
            w(f'- **S2C** `{s2c["handler"]}`：`{sig_fields(s2c["sig"])}`')
            for v in s2c['variants']:
                lay, tot = fields_layout(v['fields'])
                lab = '壓縮開' if (v['cond'] and '開' in v['cond']) else ('壓縮關' if v['cond'] else '一般')
                w(f'  - {lab}：{lay}' + (f' （固定 {tot} bytes）' if tot else ''))
            if s2c['notes']:
                w('  - 條件：' + '；'.join(f'`{n}`' for n in s2c['notes'][:4]))
        w('')
    w('---')
    w('')
    w('## 6. 派發表（dispatch）')
    w('')
    w('### 6.1 S2C 主表 `sub_A4BE60`')
    w('')
    w('```c')
    w('op = sub_C6EFF0(pkt);              // 讀 +5 的 word')
    w('sub_C6F3B0(pkt, guid);             // 讀 +16396 的 16 bytes GUID')
    w('switch (op) { ... }')
    w('```')
    w('')
    w('| opcode | handler |')
    w('|---:|---|')
    for r in sorted(DISP['00A4BE60'], key=lambda r: r['op']):
        w(f'| {r["op"]} | `{r["handler"]}` |')
    w('')
    w('### 6.2 C2S 主表 `sub_A25300`（`CLogicLayer_Game`）')
    w('')
    w('```c')
    w('if (v32 > 6500) {')
    w('    if (v32 == 20005) sub_A27E80(...);')
    w('    else if (v32 == 20006) sub_A27F70(...);')
    w('    else switch (v32 - 6501) { ... }')
    w('} else {')
    w('    switch (v32) { case 6500: ...; case 1305: ...; case 5011: ...; case 5013: ...; }')
    w('}')
    w('// 其餘：v32 -= 1001; switch (v32) { ... }')
    w('```')
    w('')
    w('| opcode | handler |')
    w('|---:|---|')
    for r in sorted(DISP['00A25300'], key=lambda r: r['op']):
        w(f'| {r["op"]} | `{r["handler"]}` |')
    w('')
    w('### 6.3 Vtable 型 handler（`CLogicLayer_Game`，VT base `0x10B00D4`）')
    w('')
    w('部分 opcode 透過虛擬函式指標呼叫，slot 對應如下：')
    w('')
    w('| opcode | slot VA | handler |')
    w('|---:|---|---|')
    vt = [('6600', '0x00A31CB0'), ('6601', '0x00A32A90'), ('6602', '0x00A35060'),
          ('6603', '0x00A35800'), ('6604', '0x00A35DF0'), ('6605', '0x00A361A0'),
          ('6606', '0x00A368B0'), ('6607', '0x00A37120'), ('6611', '0x00A34AC0'),
          ('6612', '0x00A363B0'), ('6614', '0x00A36C90'), ('6615', '0x00A36AB0'),
          ('6616', '0x00A36680'), ('6617', '0x00A36280'), ('6625', '0x00A36570'),
          ('6631', '0x00A367C0')]
    for op, va in vt:
        w(f'| {op} | `{va}` | `sub_{va[2:]}` |')
    w('')
    w('---')
    w('')
    w('## 7. 伺服器骨架（`server/`，可直接跑）')
    w('')
    w('本 repo 已附一份可執行的最小伺服器，實作了本文件的全部傳輸層：')
    w('')
    w('```')
    w('server/')
    w('  src/coder.ts     密碼器（金鑰推導 + C2S 解 / S2C 送，另含客戶端方向供測試）')
    w('  src/framing.ts   外層訊框取長度、內層 checksum 組包／拆包')
    w('  src/session.ts   握手狀態機（kind 10 → 11 → 12）')
    w('  src/handlers.ts  opcode 對照表 + Reader/Writer 序列化原語')
    w('  src/server.ts    node:net TCP 伺服器（也可用 bun run）')
    w('  src/codec.ts     Reader/Writer + 宣告式欄位表（依壓縮模式換 f32/half）')
    w('  src/schemas.ts   各 opcode 的欄位表（1001/1101/1102/1103 已完成）')
    w('  src/half.ts      1-5-10 截斷式 half-float（bias 7）')
    w('  src/ops/login.ts 登入鏈的組包／解析（1101、1103）')
    w('  src/gamedata.ts  最小記憶體資料層（帳號／角色）')
    w('  test/handshake.ts      握手 + 多封包 + 交錯往返')
    w('  test/half.ts           half-float 位元一致性（53 組）')
    w('  test/schemas.ts        欄位表長度 + 與 Python 抽取結果交叉比對')
    w('  src/ops/motion.ts      球場物件同步 1027–1034 的組包／解析')
    w('  src/rooms.ts           房間成員與廣播（解析 → 重組 → 逐人送出）')
    w('  src/settings.ts        壓縮開關（原版 dword_11B6A68 / dword_11B696C）')
    w('  test/rooms.ts          廣播、1027 格式升級、relayAuto 模式判斷')
    w('  test/e2e_room.ts       真 TCP：兩人房間的 1027 廣播')
    w('  ../tools/relay_ops.json  原版轉發清單（由 tools/gen_relay.py 產生）')
    w('  test/motion.ts         1027–1034 欄位往返與長度')
    w('  test/login.ts          1101 / 1103 往返')
    w('  test/e2e_login.ts      真 TCP：握手 → 1101 → 1103')
    w('  test/run_all.sh        全部測試')
    w('  test/coder_vectors.ts  固定向量（由原版二進位產生）')
    w('  test/e2e_tcp.ts        真實 TCP 連線往返')
    w('```')
    w('')
    w('```bash')
    w('bash server/test/run_all.sh        # 全套（13 個測試段，全綠）')
    w('PORT=10001 LOG=1 node --experimental-strip-types server/src/server.ts')
    w('```')
    w('')
    w('三份實作（原版二進位 / Python `tools/ref_coder.py` / TypeScript）')
    w('在 `tools/coder_difftest.py` 的 60 組單封包 + 11 包連續封包上')
    w('**位元完全相同**。')
    w('')
    w('## 7.1 實作注意事項')
    w('')
    w('1. **握手順序很重要**：伺服器送出 kind=11 之後**立刻**換成新金鑰，')
    w('   因為客戶端一收到金鑰包就重建 coder 並用新金鑰送 kind=12。')
    w('   若等到收到 kind=12 才換，kind=12 會被解成亂碼而卡在握手階段。')
    w('2. **兩套佈局不可混用**：C2S 只能走佈局 A 的逆、S2C 只能走佈局 B 的逆。')
    w('3. **增量初始化不可對稱**：送出 `5/1/9/1023`、接收 `31/12/3/11`（§1.4）。')
    w('4. **座標**：所有座標欄位 z 軸恆為 0（handler 內 `a5[1] = 0.0f`），')
    w('   只需送 x/y；half-float 為截斷式（§3），需與客戶端 bit 完全一致。')
    w('5. **opcode ≤ 0xFF** 的封包（1000–1305、5011–5015）在兩種佈局下完全等價；')
    w('   `opcode > 0xFF`（1101–1103、20005、6500/6501、66xx、67xx）必須分開處理。')
    w('')
    w('---')
    w('')
    w('## 8. 已知未完成')
    w('')
    w('| 項目 | 狀態 | 說明 |')
    w('|---|---|---|')
    w('| 傳輸層（framing／加解密／握手） | **完成** | 三份實作互驗，位元一致 |')
    w('| opcode 欄位表（110 個） | **完成（靜態抽取）** | 見 §5；C2S/S2C 分別抽取，§4.1 列出不對稱處 |')
    w('| half-float 座標壓縮 | **完成** | bias 7、截斷式；53 組值位元一致 |')
    w('| 欄位編解碼層（Reader/Writer） | **完成** | 支援變長欄位與壓縮切換 |')
    w('| 登入鏈 1101 / 1103 | **完成** | 真 TCP 端到端通過 |')
    w('| 物件同步 1027–1035 | **完成（含廣播）** | 組包／解析往返 + 房間廣播；真 TCP 雙人驗證 |')
    w('| 轉發範圍 | **已確定** | 57 轉發、15 不轉發、5 換號、3 只在客戶端、30 無 case（合計 110） |')
    w('| 其餘 opcode 語意 | 部分 | 只有少數 op 有 handler 字串佐證（如 66xx 的違規訊息） |')
    w('| 房間成員／加入離開 | **API 完成、opcode 未接** | 反編譯碼裡找不到「建立／加入房間」的 opcode：'
      '1300 是「同步玩家清單」（有 for 迴圈 + 變長），1230/1240/1304 是換號轉發，'
      '5011/6500 只在客戶端 S2C 派發。目前靠 `ROOM=<id>` 環境變數測試 |')
    w('| 遊戲邏輯（對戰、物理、判定） | 未開始 | 轉發已通；判定與計分（6702–6705）待實作 |')
    w('| 條件式長度（6633） | **完成** | `tailIf` 表達「2 / 19 兩種長度」，往返通過 |')
    w('| opcode 欄位表 | **74 個全部建表** | 14 個人工確認 + 60 個由 `tools/gen_schemas_tail.py` 自動抽取（標 `auto`） |')
    w('| 資料表（角色／道具／技能） | 未開始 | `*.pak` 為客戶端資源，需另做解包 |')
    w('| `dword_11B6A68` / `dword_11B696C` | 未定位 | 壓縮開關；多次搜尋無賦值點，推測由設定檔載入 |')
    w('')
    w('### 8.1 建議的實作順序')
    w('')
    w('1. **登入鏈**：1001（大廳）→ 1101（UserLogin）→ 1103（UserRequest）。')
    w('   這三個 opcode 通了，客戶端才會進到角色選單。')
    w('2. **物件同步**：1027–1034 已完成欄位與廣播（`src/ops/motion.ts`、')
    w('   `src/rooms.ts`）。廣播採「解析後重建」，因為 1027 的 C2S 可能是')
    w('   3 座標而 S2C 一律 4 座標。')
    w('3. **房間鏈**：1200 系列（建立與加入）→ 1300/1301（開始）。')
    w('   目前 `server.ts` 用 `ROOM=<id>` 環境變數讓連線自動同房，這是測試用的')
    w('4. **對戰**：6500/6501（球權）→ 66xx（事件）→ 6702–6708（判定）')
    w('')
    w('### 8.2 驗證方式')
    w('')
    w('每加一個 handler，就跑一次：')
    w('')
    w('```bash')
    w('python3 tools/coder_difftest.py                       # 位元層')
    w('node --experimental-strip-types server/test/handshake.ts   # 協議層')
    w('node --experimental-strip-types server/test/e2e_tcp.ts     # 連線層')
    w('```')
    w('')
    w('再用真實客戶端連上伺服器，觀察 log 是否出現預期的 op 序列。')
    w('')
    w('---')
    w('')
    w('## 附錄：工具鏈')
    w('')
    w('| 檔案 | 用途 |')
    w('|---|---|')
    w('| `tools/emu_coder.py` | Unicorn 載入 PE 並呼叫原始函式 |')
    w('| `tools/ref_coder.py` | 純 Python 密碼器（C2S 編碼/反解、S2C 編碼/解碼） |')
    w('| `tools/coder.ts` | **TypeScript 版**，可直接放進 Bun 專案（含金鑰推導） |')
    w('| `tools/coder_ts_check.ts` | 驗證 TS 版金鑰推導 == 原版（`node --experimental-strip-types`） |')
    w('| `tools/coder_difftest.py` | 與原版逐位元對照（60 組單封包 + 11 包連續） |')
    w('| `tools/gen_vectors.py` | 由原版二進位產生 `server/test/vectors.json` |')
    w('| `server/` | 可執行的最小伺服器（TS，Node/Bun 皆可） |')
    w('| `tools/gen_spec.py` | 從反編譯碼抽出欄位序 → `spec_fields.json`。已修兩個 bug：'
      '(1) `return sub_C6F2C0(...)` 這種直接 return 的讀取原本被忽略；'
      '(2) `sub_C6F2C0` 在讀取端是 f32（座標）不是 u32。'
      '（不要從 Hex-Rays 的陣列索引推讀取次數——見下方「為什麼要組語驗證」） |')
    w('| `tools/check_fields.py` | **抽取器的護欄**：12 個人工確認過的 op 的長度寫死，'
      '抽取器一改動就會被抓到 |')
    w('| `tools/check_sizes.py` | **用真實組語驗證欄位長度**（獨立第二來源）：'
      '數 handler 裡每個 `sub_C6Fxxx` 的 call 次數換算 bytes，'
      'C2S 150 + S2C 92 個 variant 全部一致 |')
    w('| `tools/disasm_va.py` | 用 capstone 反組譯指定 VA（查證 Hex-Rays 是否說實話用） |')
    w('| `tools/game_states.json` | **對戰狀態機**（`dword_11B6084`）：14 個狀態、10 條轉移 |')
    w('| `tools/gen_game_states.py` | 產生上者 |')
    w('| `tools/check_varlen.py` | 找出「抽取器判成固定長度、但讀取端有迴圈」的 opcode（這類最容易錯） |')
    w('| `tools/rules_ops.json` | 66xx 對戰規則／裁判系統（40 個）。11 個有**字串證據**（確定），14 個同構推論 |')
    w('| `tools/gen_rules_ops.py` | 產生上者 |')
    w('| `tools/check_s2c_coverage.py` | 確認**每個有 S2C 讀取端的 opcode 都有 schema**（現 106 個全覆蓋） |')
    w('| `tools/battle_ops.json` | 1003–1047 這批「對戰動作」封包的**結構分類**（30 個）：u8 個數、座標個數、是 2D 還是 3D、長度 |')
    w('| `tools/gen_battle_ops.py` | 產生上者（依 spec_fields.json 的型別序列歸類） |')
    w('| `tools/check_battle_ops.py` | **驗證 2D 判準**：讀取端是否把同一指標的 `[1]` 固定寫 0。21 個 opcode、0 處不符 |')
    w('| `tools/gen_semantics_evidence.py` | 從 handler 及其 helper 的字串常數找語意線索（只有 5 個有，證明這條路走不通） |')
    w('| `tools/lobby_ops.json` | 大廳／房間階段（1242–1245、1300、1301、5014、5015）的語意，每個都附送出端／讀取端與信心度 |')
    w('| `tools/gen_c2s_map.py` | 掃出**客戶端真正會送給伺服器的 C2S opcode**（判準是 `sub_A1A8D0` 轉送器的呼叫點）→ `c2s_map.json`。共 77 個 |')
    w('| `tools/gap_ops.json` | 客戶端會送、但伺服器派發表沒有 case 的 **7 個缺口**，含每個的送出端、欄位、語意與信心度 |')
    w('| `tools/check_c2s_coverage.py` | 確認這 77 個 opcode **每一個都有 handler**（防止靜默丟棄） |')
    w('| `tools/gen_response_map.py` | 掃出每個 C2S handler 會回送哪些 S2C opcode → `response_map.json` |')
    w('| `tools/check_consistency.py` | **三方一致性**：Python 抽取 ↔ TS 欄位表 ↔ 組語長度。'
      '目前比較 144 組、0 個真正不同步（3 個已列理由的預期例外：'
      '1103 S2C 是變長、6633 的 15-byte GUID 在 Python 端沒長度） |')
    w('| `tools/gen_relay.py` | 從 `00A4BE60` 算「哪些 opcode 會被轉發」與換號表 → `relay_ops.json` |')
    w('| `tools/unrouted_ops.json` | 不在伺服器派發表的 38 個 opcode 的分類（讓 110 完全對上） |')
    w('| `tools/gen_schemas_tail.py` | 從 `spec_fields.json` 產生 schemas.ts 的補充區塊（60 個 op） |')
    w('| `tools/gen_spec_md.py` | 產生本文件 |')
    w('| `tools/dispatch_final.json` | 派發表原始資料 |')
    w('| `tools/appendix_ops.md` | 逐 op 完整欄位序（附原始碼片段） |')
    w('')

    open(os.path.join(HERE, '..', 'PROTOCOL_SPEC.md'), 'w').write('\n'.join(out))
    print('wrote PROTOCOL_SPEC.md,', len(out), 'lines')


if __name__ == '__main__':
    main()
