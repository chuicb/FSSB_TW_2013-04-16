#!/usr/bin/env python3
"""make_doc.py — regenerate ../PROTOCOL.md from the tables in .rev/.

    python3 .rev/make_doc.py

Everything that is derived from a generated table (layer ids, the sub_5ECE70 pre-dispatcher,
the statistics) is read from the JSON files here, so the document cannot drift from them.
"""
import collections
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "PROTOCOL.md")


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


layers = load("layer_ids.json")
pre = load("sub_5ECE70.json")
ops = load("c2h_opcodes.json")
disp = load("dispatch_all.json")
h2c = load("h2c_raw_walk2.json")
fwd = load("c2h_forward_resolved.json")
net = load("net_opcodes.json")
lay = load("c2h_layouts.json")
try:
    sem = load("c2h_field_sem.json")
except Exception:
    sem = []

# ---------------------------------------------------------------- statistics
n_ops = len(ops)
by_slot = {}
for e in ops:
    by_slot.setdefault(e["slot"], [0, 0])
    by_slot[e["slot"]][0] += 1
    if e["layout"].strip():
        by_slot[e["slot"]][1] += 1
n_layout = sum(v[1] for v in by_slot.values())
n_classes = len({e["cls"] for e in ops})
n_handlers = len({e["handler"] for e in ops if e["handler"]})
n_conf = {}
for e in ops:
    n_conf[e.get("conf")] = n_conf.get(e.get("conf"), 0) + 1
s40_ops = sorted({int(e["op"]) for e in ops if e["slot"] == "s40" and e["op"] != "default"})
s43_ops = sorted({int(e["op"]) for e in ops if e["slot"] == "s43" and e["op"] != "default"})
n_default = sum(1 for e in ops if e["op"] == "default")
n_cond = sum(1 for e in ops if e.get("cond"))
n_alt = sum(1 for e in ops if e.get("alts"))
n_ann = sum(1 for e in ops if " | " in e["layout"])
n_sentinel = sum(1 for e in ops if "x!=-1" in e["layout"])
_how = {}
for e in ops:
    h = e.get("how") or ""
    if h.startswith("sub-dispatch"):
        k = "sub-dispatch"
    elif h.startswith("union"):
        k = "union"
    elif h.startswith("no payload read"):
        k = "no payload read"
    elif h.startswith("case"):
        k = "case body"
    elif h.startswith("pre-dispatch"):
        k = "pre-dispatch"
    elif h.startswith("alternatives"):
        k = "if/else 替代"
    else:
        k = "其他"
    _how[k] = _how.get(k, 0) + 1
how_dist = "、".join("%s %d" % (k, v) for k, v in sorted(_how.items(), key=lambda kv: -kv[1]))
n_disp40 = sum(c.get("s40_n") or 0 for c in disp)
n_disp43 = sum(c.get("s43_n") or 0 for c in disp)
n_h2c_sites = len(h2c)
n_h2c_ops = len({s["op"] for s in h2c})
n_h2c_fields = sum(1 for s in h2c if s.get("fields"))
n_h2c_total = sum(1 for s in h2c if s.get("total") not in (None, "?"))
n_h2c_empty = sum(1 for s in h2c if not s["layout"])
h2c_by_op = {}
for s in h2c:
    h2c_by_op.setdefault(s["op"], []).append(s)
n_h2c_multi = sum(1 for v in h2c_by_op.values() if len({x["layout"] for x in v}) > 1)
n_fwd = len(fwd)
n_fwd_layout = sum(1 for v in fwd.values() if v.get("layout"))
n_net = len(net)
n_net_pairs = sum(len(v) for v in net.values())
n_lay = len(lay)
n_lay_l = sum(1 for v in lay.values() if v.get("layout"))
n_union = sum(1 for e in ops if (e.get("how") or "").startswith("union"))
n_med = sum(1 for e in ops if e.get("conf") == "med")
n_multi = sum(1 for e in ops if " | alt: {" in e["layout"] and " op " in e["layout"])
_audit = os.path.join(HERE, "ref", "layout_audit.txt")
audit = (open(_audit, encoding="utf-8").read().rstrip() if os.path.exists(_audit)
         else "(run: node --experimental-strip-types .rev/ref/layout_audit.ts > .rev/ref/layout_audit.txt)")

# Keep this distinct from n_multi (multi-target forwarding entries).
_m = re.search(r"^\s*(\d+)\s+more than one group at one level:", audit, re.M)
if not _m:
    raise ValueError("layout audit is missing its multi-group warning count")
n_multi_group = int(_m.group(1))

# ---------------------------------------------------------------- field semantics (v18)
def _role(r):
    """the role a field's `role` string is counted under in the table below"""
    if r.startswith("enum / level"):
        return "enum / level"
    if r.startswith("sentinel / optional"):
        return "sentinel / optional"
    if r.startswith("flag; range"):
        return "flag; range"
    return r


sem_fields = [f for e in sem for f in e.get("fields", [])]
sem_roles = collections.Counter(_role(f["role"]) for f in sem_fields)
sem_conf = collections.Counter(f["conf"] for f in sem_fields)
sem_n = len(sem_fields)
sem_entries = len(sem)
sem_err = sum(1 for e in sem if e.get("error"))
sem_nofields = sum(1 for e in sem if not e.get("fields"))
sem_allunk = sum(1 for e in sem if e.get("fields") and all(_role(f["role"]) == "unknown" for f in e["fields"]))
sem_subop = sum(1 for e in sem if any(_role(f["role"]) == "sub-opcode" for f in e["fields"]))
sem_result = sum(1 for e in sem if any(
    f["off"] == 0 and f["type"] == "u32" and _role(f["role"]) == "enum / level" and "," in f["role"]
    for f in e["fields"]))
sem_str = collections.Counter(f["size"] for f in sem_fields
                              if _role(f["role"]) == "string" and f["type"] in ("bytes", "str", "vbytes"))
sem_all = collections.Counter(f["size"] for f in sem_fields if f["type"] in ("bytes", "str", "vbytes"))
sem_ev = sum(len(e.get("ev_raw") or []) for e in sem)
sem_unmapped = sum(e.get("n_unmapped") or 0 for e in sem)
sem_parts = sum(1 for e in sem if e.get("parts"))
sem_partrows = sum(1 for f in sem_fields if f.get("part"))
sem_dyn = sum(1 for f in sem_fields if f.get("dyn"))
sem_indirect = sum(1 for f in sem_fields if f.get("indirect"))
sem_fwd = sum(1 for f in sem_fields if f.get("via"))
sem_guess = sum(1 for f in sem_fields if set(f.get("flags") or []) & {"align", "part", "cat"})
sem_lit = sum(e.get("n_lit") or 0 for e in sem)
sem_litbad = sum(len(e.get("lit_bad") or []) for e in sem)
sem_c2hbad = sum(len(e.get("c2h_bad") or []) for e in sem)
sem_str_on_bytes = sum(1 for f in sem_fields if "str_on_bytes" in (f.get("flags") or []))
sem_on_pad = sum(1 for f in sem_fields if "on_pad" in (f.get("flags") or []))
sem_bound_entries = sum(1 for e in sem if e.get("bounds"))
sem_bound_groups = sum(len(e.get("bounds") or []) for e in sem)
sem_bound_known = sum(1 for e in sem for b in (e.get("bounds") or []) if b.get("handler"))
sem_count_bound = sem_roles.get("count", 0)
sem_count_other = sem_roles.get("count (loop bound, not a group bound)", 0)
sem_count_callee = sem_roles.get("count (a callee loops over it)", 0)
_struct = os.path.join(HERE, "ref", "sem_struct.txt")
sem_struct = (open(_struct, encoding="utf-8").read().rstrip() if os.path.exists(_struct)
              else "(run: node --experimental-strip-types .rev/ref/sem_struct_check.ts "
                   ".rev/c2h_field_sem.json .rev/ref/sem_struct.txt /tmp/sem_struct.json)")

ROLE_DESC = {
    "string": "文字使用證據（固定長度或變長；須逐使用點確認 NUL 要求）",
    "flag": "只與 0 / 1 比較 → 旗標",
    "enum / level": "與 2 個以上常數比較 → 列舉 / 等級",
    "count": "當迴圈界限 → 數量",
    "sub-opcode": "被 `switch` → 第二層子 opcode",
    "number (formatted)": "經 `itoa` / `sprintf` 轉成文字（多半是 id 或數值顯示）",
    "number (arithmetic use)": "出現在算術運算中（推論為數值）",
    "value passed on": "直接當參數傳給其他函式（含 vtable 呼叫）",
    "stored in object member": "存進另一個物件的成員（singleton / game state）",
    "member state (use not located)": "存入 `this+N`，class 內找不到其他用法",
    "unused in handler": "讀入後在函式內沒有任何使用（dead store）",
    "blob (copied)": "整段被 `memcpy` 複製（多半是 struct 的一部分）",
    "struct member (bulk copy)": "位於整段複製的結構內，欄位邊界是推斷",
    "raw bytes": "沒有字串 / 複製證據的 byte 陣列",
    "name": "文字且對應的 UI 名稱含 name",
    "id / index": "被當成陣列索引",
    "value (UI related)": "與 UI widget / 文字資源同段出現",
    "unknown": "找不到比較、格式、字串或呼叫等用法",
    "flag; range": "只與 0 / 1 比較（旗標），另外有範圍檢查（`> 0`、`>= 3`、`> 0x400` …）",
    "sentinel / optional": "只被拿來和哨兵值比較（`!= -1`、`!= 0`）→ 該欄位是選擇性的",
    "count (loop bound, not a group bound)": "是某個迴圈的界限，但不是 layout 內任何群組的次數（上限、位元數、要填的筆數…）",
    "count (a callee loops over it)": "值被傳給某個函式，而那個函式拿它當迴圈界限（不是讀取處本身用的）",
    "string (part of a char buffer)": "字元陣列的一部分（整段被當成字串處理）",
    "number as text": "經數字轉字串函式輸出",
    "compared with runtime value": "與另一個執行期變數比較（不是常數）",
    "value (UI related)": "與 UI widget / 文字資源同段出現",
}
sem_rows = []
for r, n in sem_roles.most_common():
    sem_rows.append("| %s | %d | %.1f%% | %s |" % (r, n, 100.0 * n / max(sem_n, 1), ROLE_DESC.get(r, "")))
sem_table = "\n".join(sem_rows)

STR_NOTE = {
    "15": "**角色名稱 / 角色 id**（已驗證：`text_charid`、`textinput_charid`、`text_char_id`、`text_gameid`、`text_clubmembername`、`text_master`）",
    "17": "**房間密碼**（Room s43 8024 → `textinput_roompass`）、**社團名稱**（ClubList s43 6446 → `text_clubname`）",
    "33": "**房間標題**（Room s43 8024 → `textinput_roomtitle`）；AllUserPaper s43 83xx 的 `Source` 推論為公告標題",
    "21": "21-byte 欄位（ClubList / ClubLobby；推論為日期時間字串，不保證 21 個字元）",
    "41": "較長文字或結構（Popup s40 1 的 73-byte 結構）",
    "nul": "**變長、NUL 結尾、無長度前綴**（Lobby s43 5002 的聊天本文）",
    "101": "長文字（推論：公告 / 說明）",
}
str_rows = []
for sz, n in sem_str.most_common(8):
    name = "str" if sz == "nul" else "bytes[%s]" % sz
    str_rows.append("| `%s` | %d | %d | %s |" % (name, n, sem_all.get(sz, n), STR_NOTE.get(str(sz), "—")))
sem_str_table = "\n".join(str_rows)

sem_section = """---

## 12. 欄位語意（v19）

### 12.0 怎麼讀這一節

* **一筆資料 = 一個 `(class, slot, opcode)`**：`slot` 是 vtable slot（s40 / s43），`opcode` 是封包裡的數字。
  同一個 opcode 在不同 class 的 layout 可能不同，所以一定要三個一起看。
* **layout** 由左到右就是封包裡的 byte 順序：`u32 u16 bytes[15] {u32 u32}xv9` = 4 bytes + 2 bytes + 15 bytes，
  後面接 `v9` 組「4 + 4 bytes」（`v9` 是前面讀到的某個值）。
* **位移** 是欄位在封包裡的位置。固定次數的群組（`x5`）已展開成 5 筆；變動次數的群組（`xv9`）或長度未知欄位之後，
  位移是「常數 + 變數」（表中的 `dyn`，例如 `+24 + 4*n18`）。這時**同一個常數位移會有兩筆**——
  群組內的第 1 筆和群組後面的欄位——要看 `loop` 欄區分（`loop = v18` 表示在 `xv18` 群組內）。
* **角色（role）** 是「這個值在 client 程式裡被怎麼用」的分類，不是欄位名稱；**信心（conf）**：
  high = 證據來自讀取處本身或同一個 handler，med = 來自同 class 的其他函式或 callee，low = 沒有直接證據。
* 標 **已驗證** 的部分是我逐行對照過反編譯碼；標 **推論** 的部分請以實機封包確認。

### 12.1 做法

* 在 `c2h.py` 加 `READ_LOG` hook：`c2h.READ_LOG = []` 時，`extract_follow` / `extract_case_follow`
  會把每一次 payload 讀取（`read` / `copy` / `seq`）記成 `{fn, st, a, el, k, loop, src}`。
  hook 開 / 關的 layout 輸出完全相同（3987 個候選 handler 逐項比對，0 差異），所以不改變既有表。
* `.rev/sem.py` 對 %(sem_entries)d 個有 layout 的項目重跑提取（`sub-dispatch` 的 part 直接重播
  `c2h_merge2.build`，才會拿到真正被呼叫的 handler），對每個欄位：
  1. 解析讀取陳述句的目的（`this+N` / local / 陣列 / 透過指標存入其他物件）；
  2. 以別名追蹤（`v7 = v50;`、`sprintf(Buffer, "%%s", v)`、`itoa(v, Buffer, 10)`）收集**直接證據**：
     比較常數、`switch`、迴圈界限、字串函式、格式字串、UI widget 名稱（`sub_C3B7F0(this, "text_xxx")`
     的結果出現在同一行）、呼叫參數（含 vtable 呼叫）；
  3. 對 `this+N` 目的，另外掃描整個 class closure（vtable 目標 + 以 `this` 為第一參數的 member call）
     裡所有 `this+N` 的用法；對傳給 `sub_X` 的值，再看 `sub_X` 內部怎麼用該參數；
  4. 依證據分類角色與信心（high = 證據來自讀取處本身或其餘 handler；med = 來自 class 其他函式或 callee；
     low = 沒有證據）。
* 產出 `.rev/c2h_field_sem.json`（每個欄位：offset、型別、大小、loop、目的、角色、信心、證據、讀取陳述句）
  與 `.rev/c2h_field_sem.txt`（人讀版）。offset 是**線上位移**：固定次數的群組（`x5`）已展開；
  變動次數的群組（`xvN`）或長度未知欄位之後的位移以 `+N*size` / `+v79` 標示。
* 人工核對的部分整理在 `.rev/field_sem_notes.md`。
* v19 的校正：
  * **多個 part 的 union 項目**（%(sem_parts)d 筆，例如 `case` + `sub_XXXXXX@0`）：整包 layout 是各 part 依 byte 位移合併的結果，
    兩份 part 對同一段 byte 的看法不同時，合併後的順序對誰都不是真位移；因此每個 part 各自用自己的 layout 對應，
    欄位上另標 `part`（%(sem_partrows)d 個欄位）。
  * **欄位分組鍵**加入 loop 路徑與位移公式：群組的界限欄位與群組內第 1 筆的常數位移相同時，舊版會把兩者併成同一列
    （CreateChar_PCBang s43 8503 的 `v16` 與 `v19`、Channel s43 3512 的 `v8` 與 `v6`…）。
  * **`u8 count` / `u16 count`** 依 `layout.ts` 的規則是「名為 count 的純量」，不是 4 bytes 的 count token
    （Room_AI s43 8252 等 24 筆 / 319 列）。
  * **callee 證據**會標記：只因為「被傳給的函式拿它當迴圈界限」時，角色是 `count (a callee loops over it)`。
  * **文字位移**（陳述句裡直接寫出的 payload 位移，如 `*(a2 + 1)`、`a2[4]`）另外算出，作為 mapping 的交叉檢查。
  * **界限對照** `bounds`：每個 `{…}xvN` 群組，reader 會用的界限元素與 handler 實際迴圈用的欄位不同時列出。

### 12.2 覆蓋率

%(sem_entries)d 個項目、%(sem_n)d 個欄位，%(sem_err)d 個工具回報錯誤（不代表協定零錯誤）。信心：high %(sem_high)d、med %(sem_med)d、low %(sem_low)d。

| 角色 | 欄位數 | 佔比 | 說明 |
|---|---:|---:|---|
%(sem_table)s

* 整包欄位都是 `unknown` 的項目：%(sem_allunk)d；完全沒有讀取事件的項目：%(sem_nofields)d。
* 有第二層子 opcode 的項目：%(sem_subop)d；offset 0 是 u32 且與多個常數比較的項目（結果碼候選）：%(sem_result)d。
* 讀取事件共 %(sem_ev)d 個，其中 %(sem_unmapped)d 個沒有對到 layout 欄位（見 12.6）。
* 位移公式含變數的欄位 %(sem_dyn)d 個；證據是間接取得的 %(sem_indirect)d 個；由另一個項目轉送而來 %(sem_fwd)d 個。
* 對應位置是猜的（flags 含 `align` / `part` / `cat`）：%(sem_guess)d 個欄位——這些欄位的位移只保證「型別與大小相符」。
* `count` 類角色共 %(sem_count_all)d 個：標為群組界限（仍含待核對項目）%(sem_count_bound)d、其他迴圈界限 %(sem_count_other)d、
  只有 callee 在用 %(sem_count_callee)d。
* 文字位移交叉檢查：%(sem_lit)d 個事件有明確位移，%(sem_litbad)d 個與 layout 不一致；
  與 `c2h` 提取器自身的位移（`a`）不一致 %(sem_c2hbad)d 個。
* **界限對照**（`bounds`）：%(sem_bound_groups)d 個群組（%(sem_bound_entries)d 個項目）的 reader 界限不是 count 欄位，
  其中 %(sem_bound_known)d 個能指出 handler 實際用的界限（見 12.6）。

### 12.3 字串欄位（依使用點判讀，不以寬度保證 NUL）

| 欄位 | string 角色 | 出現次數 | 語意 |
|---|---:|---:|---|
%(sem_str_table)s

上述是使用點的分類統計，不表示每個同寬 `bytes[n]` 都是字串，也不保證收到的資料一定含 NUL。
例如 §12.8 的 Rename 只做定長 `memcpy`。文字編碼尚未確認，不可因 TypeScript 參考工具使用 UTF-8 就認定客戶端也使用 UTF-8。

以下是已核對的具體案例，不應外推到所有相同型別：

* `u8 len` + `bytes[len]` 是**長度前綴字串**，內容仍須 NUL 結尾（ClubList s43 6446 的社團簡介；
  `sub_4459C0` 以 `strlen + 1` 配置）。
* 三個 u8 依序是 `(年 − 2000, 月, 日)`（ClubList s43 6446 → `T_INFO_CLUB_002` → `text_opendate`）。
* `bytes[15]` 之後的 u8 常是位置 / 階級 / 等級這類小型列舉（PopupClub s40 1：位置 0 C、1 F、2 G、3 PF、4 SF、5 PG、6 SG）。

### 12.4 逐項範例（已驗證，詳見 `.rev/field_sem_notes.md`）

**Room s43 8024（房間資訊）** `u32 u32 bytes[33] bytes[17] u32 {u16 u16}x5 pad[4] u32 u16 u8 u32 u32 u32`

| 位移 | 欄位 | 語意 |
|---|---|---|
| +0 | u32 | 房間 id（`itoa` → `text_roomid`） |
| +8 | bytes[33] | 房間標題（`textinput_roomtitle`） |
| +41 | bytes[17] | 房間密碼（`strlen != 0` → `textinput_roompass`） |
| +62 / +64 | u16 ×5 / u16 ×5 | 每組 4 bytes：位置碼（`switch` → `sub_C407F0`）+ 未使用 |
| +82 | pad[4] | 跳過 |
| +97 / +101 | u32 / u32 | 未使用（dead store） |

**Lobby s43 7108（加入房間 / 對戰結果）** `u32 u32 | v95: {0: u32 bytes[33] bytes[17] u32 u32 u32 u32 u32 u8 u32 u16 u16 {u32 u16 u32}xv86}`

| 位移 | 欄位 | 語意 |
|---|---|---|
| +0 | u32 | 類型：0 / 2 → 房間路徑；1 → 另一路徑；其他忽略 |
| +4 | u32 | 子 opcode：0 → 房間資訊；-1 → `T_MSG_MATCH_044`；-20 → `T_MSG_TOURNAMENT_014` |
| +8 | u32 | 結果碼：3 → `T_MSG_MATCH_042`、2 → `T_MSG_MATCH_043` |
| +45 | bytes[17] | 房間密碼 |
| +62 | u32 | 房間 id（`sub_7127C0(this, v85)`） |
| +66 | u32 | 記錄數（`for (i = 0; i < v86; ++i)`） |
| +70 / +74 / +78 / +82 / +83 | u32 ×3、u8、u32 | 未使用 |
| +87 / +89 | u16 / u16 | 門檻（`-1` 不檢查）與被比較的值（game state +4236） |
| +91 | {u32 u16 u32} × v86 | 每筆 10 bytes，讀入後未使用（仍決定長度） |

**PopupClub s40 1（社團成員）** `u8 {bytes[15] u8 u8 u8 u8 u16}xv9`（每筆 21 bytes）

| 位移 | 欄位 | 語意 |
|---|---|---|
| +0 | u8 | 成員數 |
| +1 | bytes[15] | 角色名稱（`text_clubmembername`） |
| +16 | u8 | 社團階級：2 / 4 / 9 → `T_INFO_CLUB_013` / `014` / `015` |
| +17 | u8 | 位置：0 C、1 F、2 G、3 PF、4 SF、5 PG、6 SG |
| +18 | u8 | 等級（`itoa`） |
| +19 / +20 | u8 / u16 | 未在此 UI 使用 |

**Lobby s43 5002（聊天）** `u32 u8 | v37: {v37 == 5: u32 bytes[15] u32 str; else: bytes[15] u32 str}`

| 位移 | 欄位 | 語意 |
|---|---|---|
| +0 | u32 | 頻道：0 大廳、2 社團、3 密語、5 系統、12 團體戰 |
| +4 | u8 | 顏色旗標 |
| +5 | u32（僅頻道 5） | 系統訊息種類（≠ 0 → `T_MSG_CHAT_001`） |
| +5 / +9 | bytes[15] | 發送者名稱 |
| +20 / +24 | u32 | 傳給 `sub_585E40`（推論：樣式 / 顏色） |
| +24 / +28 | str | 訊息本文（NUL 結尾、無長度前綴） |

### 12.5 限制

1. `unknown`（%(sem_unk)d 個欄位）：值被讀進 local 或 `this+N`，但在 handler 與 class closure 內找不到
   比較 / 格式 / 字串 / 呼叫等用法；多半是「存起來、由別的物件讀」。
2. `value passed on`：只看到被當參數傳出去，真正的語意在 callee（表中附 callee 內的用法）。
3. `member state (use not located)`：純 setter 型 handler（如 `CInterfaceLayer_Popup::sub_782BA0`），
   語意在呼叫端。
4. `unused in handler`：目前分析範圍未找到後續使用；不證明其他路徑也不使用，不能直接推論伺服器可送任意值。**長度與後續欄位對齊仍須保留**。
5. `struct member (bulk copy)` / `blob (copied)`：整段被 `memcpy` 進某個 struct，欄位邊界是提取器的推斷。
6. 角色是**證據的分類**，不是命名保證；重寫時應以實機封包驗證。

### 12.6 已知缺口與待確認（v19 盤點）

**已驗證**

* `count` 角色的六種情形（逐一讀過 handler）：
  * 群組的界限，但 layout 沒把名字標上去：Lobby s43 6354 / RandomCardShop s43 6354 的 `v27`（u16@62）。
  * 上限，與迴圈計數器比較：Channel s43 7418 的 `v18` / `v17`（`if (i < v18)`，在 `for (i < v14)` 內）。
  * 固定表格要填幾筆：Rank s43 6154 的 `v98`（`for (j < 15) if (j >= v98) 清空 else 讀 4 + 15 bytes`）。
  * 列舉值 + 有上限的迴圈：PopupItemBag s40 0 的 `v95`（與 0 / 7 / 701–799 比較，`for (k < v95 && k < 2)`）；真正的數量是 `v106`。
  * 不是數量：Room_AI s43 8252 的 `v11`（u8@3）是 bitmask `v8` 要展開的位元數；CreateChar_PCBang s43 8503 的 `v19` 是
    `customize\\item\\i%%4d.xml` 的道具 id；MySkillShop s43 6116 的 `v62`（u32@0）是總數，頁數 = `(v62 - 1) / 20 + 1`。
  * 只有 callee 在用：ClubLobby s40 8 的 `v44` → `sub_646280` 走 linked list `v44` 步（並檢查 `< 6`）。
* 文字位移的兩條規則（C 語意）：`*(T *)(pv + N)` 是 `N * sizeof(*pv)`；`*(T *)((char *)pv + N)` 是 byte 位移。
  handler 會自己推進 payload 指標時（Game s40 1 的 `a2 = Srca + 1`），該陳述句的位移是相對游標，不列入檢查。
* **layout 的群組界限不一定等於 handler 的界限**：`layout.ts` 讀 `{…}xvN` 的次數時，若沒有純量叫 `vN`，
  會取「群組前最後一個純量」；提取器只在群組上標 `xvN`，沒有把讀進 `vN` 的純量命名。
  v19 逐項比對後列出 %(sem_bound_groups)d 個群組（%(sem_bound_entries)d 個項目，`bounds` 欄位），
  其中 %(sem_bound_known)d 個能指出 handler 實際用的界限。已驗證的例子：
  Channel s43 3510（reader 用 u32@12，handler 用 `v18 = *a2` u32@0）、Channel s43 3506（u32@12 vs `v19` u32@0）、
  AllUserPaper s43 8367（u32@16 vs `v28 = a2[3]` u32@12）。**實作前應回查 handler；`bounds.handler` 是定位線索，不是全面驗證過的規格**；
  修表的做法是在 layout 字串裡把界限純量命名（`u32 v18 u32 u32 u32 {…}xv18`）。

**待確認（推論）**

1. **Result s40 1 / 2**（`007FCE80` / `007FE1C0` → `007FF510`）：目的地是 `v30[15 * i + N]` 這類帶迴圈索引的運算式，
   同一句陳述句會以不同位移重複出現；只靠線上位移無法分開，需要「目的地運算式」規則。
2. **`||` 替代臂**：ClubLobby s40 6、ClubList s40 6、ItemShop s40 0、UserInfo s40 0 的兩臂讀同一組欄位（u16@5、u32@30）
   約 8 次，陳述句完全相同，需要迭代索引才能對應。
3. **PopupRenameConfirm s40 0**（`007C4500`）：v20 已確認舊表串接了互斥分支；
   正確 byte 位移為 0/1：8、23；2/3：4、21；4/5：4、19。人工修正表與測試見 §12.8，通用提取器仍待修正。
4. **handler 內讀到非 payload 指標**：`memcpy(v9, Src, Size)`（Channel s40 29、ClubLobby s40 41）、
   `strcpy((char *)(this + 596), Source)`（Channel s40 200）、Channel / ClubLobby s43 5202、ClubLobby s43 7201、
   Mission / VSLobby s43 6753 與 6762。
5. **型別與 layout 不符**：`str` 讀在 `bytes[n]` 上 %(sem_str_on_bytes)d 個、值讀在 `pad[n]` 上 %(sem_on_pad)d 個
   （ClubList s40 6 的 `strcpy` 對到 `pad[4]`）。
6. 語意分析器的文字位移警示共 %(sem_litbad)d 個；此數字的範圍與下節獨立檢查不同，不應互換。
   獨立檢查剩餘 3 個矛盾：MySpecialTeam s43 6420 的 `a2[1]`（C 位移 4、對應位移 21），
   以及 PopupRenameConfirm s40 0 的兩筆複製（21 對到 55、19 對到 87）。
7. **分支歸屬仍有歧義**：VSLobby s43 5002 的 +5 / +20 / +24 三列，Python 與 TypeScript
   對 `v37 == 5`／`else` 的判定不同；這同時造成 3 個不存在於該分支的欄位警示與 1 個位移公式警示。
   「不在 if 內就歸 else」尚未證實，不能據此直接修表。
8. **個別計數欄位**：CreateChar_PCBang s43 8503 已追蹤游標，`v16` 位於 `20 + 4*v18`，
   不是固定 +24；巢狀群組需按每筆 `v17` 累加（§12.8）。MySpecialTeam s43 6714 的 +6 `v9`
   在目前語意表中仍沒有欄位列；人工筆記不是已完成對應的證明。

9. **Login s43 1004 的成功分支缺漏**：原表 `u32 | v77: {-50: bytes[128]}` 沒有描述 `v77 == 0` 分支。
   新一輪逐行追蹤確認其非負計數 `n` 的最小涵蓋長度為 `77 + 8*n`，不是只有 u32 狀態碼；
   byte 位移與待確認的請求／回應配對見 [server/docs/login-trace.md](server/docs/login-trace.md)。
   已補人工修正表、來源指紋與未註冊的 Server packet codec（§12.8 D），原始自動表仍未覆寫。

### 12.7 獨立結構檢查（`.rev/ref/sem_struct_check.ts`）

以 TypeScript 重新實作 layout 解析與事件對應，和 `sem.py` 的結果逐欄位、逐事件比對（輸出存成 `.rev/ref/sem_struct.txt`）：

```
%(sem_struct)s
```

**如何閱讀這份報告**

* 「獨立」指使用另一套語言與解析器重算；仍共用反編譯來源及部分對應假設，並非實機封包驗證。
* 69 筆 count 角色警示中，32 筆是 handler 的界限與 reader 選用的欄位不同；其餘 37 筆涉及
  註解分支外的界限、重複群組路徑，或被對到更深一層的純量。不能把 69 筆全當作錯誤角色。
* `bounds` 的 254 個警示群組與獨立檢查的 167 個群組採不同彙整範圍；167/167 對上只表示
  該檢查範圍內一致，**不表示所有群組界限均已驗證**。共同限制包括未保留完整分支前綴、
  重複路徑合併，以及沒有前置純量時 reader 取群組內第一個純量的特殊規則。
* 2,983 個「without a row」表示沒有對應語意列，**不能推論客戶端從未讀取**；其中 2,135 個在註解分支內。
* 事件可因跨欄位複製拆成多個對應，所以 mapped 與 unmapped 不一定能直接相加還原原始事件數。
* 剩餘 11 個對應差異分為 3 個分支歧義及 8 個旗標差異；後者不是已確認的位元組位移錯誤。

**建議修復順序**：將 §12.8 已核對的分支與群組計數規則整合進提取器，再處理 Result 的子分派
（兩個項目各有 85 個未對應事件，其中各 75 個來自子分派），最後改善替代分支及欄位命名。修復前應保留原始表與警示，
不要以推論覆寫成確定規格。
""" % dict(
    sem_entries=sem_entries, sem_n=sem_n, sem_err=sem_err,
    sem_high=sem_conf.get("high", 0), sem_med=sem_conf.get("med", 0), sem_low=sem_conf.get("low", 0),
    sem_table=sem_table, sem_str_table=sem_str_table,
    sem_allunk=sem_allunk, sem_nofields=sem_nofields, sem_subop=sem_subop, sem_result=sem_result,
    sem_unk=sem_roles.get("unknown", 0),
    sem_ev=sem_ev, sem_unmapped=sem_unmapped, sem_parts=sem_parts, sem_partrows=sem_partrows,
    sem_dyn=sem_dyn, sem_indirect=sem_indirect, sem_fwd=sem_fwd, sem_guess=sem_guess,
    sem_lit=sem_lit, sem_litbad=sem_litbad, sem_c2hbad=sem_c2hbad,
    sem_str_on_bytes=sem_str_on_bytes, sem_on_pad=sem_on_pad,
    sem_bound_entries=sem_bound_entries, sem_bound_groups=sem_bound_groups, sem_bound_known=sem_bound_known,
    sem_count_all=sem_count_bound + sem_count_other + sem_count_callee,
    sem_count_bound=sem_count_bound, sem_count_other=sem_count_other, sem_count_callee=sem_count_callee,
    sem_struct=sem_struct,
)

sem_section += "\n" + open(os.path.join(HERE, "verified_layout_notes.md"), encoding="utf-8").read()

# ---------------------------------------------------------------- tables
rows = []
items = sorted(layers.items(), key=lambda kv: int(kv[0]))
for i in range(0, len(items), 3):
    cells = []
    for k, v in items[i:i + 3]:
        cells.append("`%s` | %s" % (k, v.replace("CInterfaceLayer_", "").replace("CInterface", "CInterface*")))
    while len(cells) < 3:
        cells.append(" | ")
    rows.append("| " + " | ".join(cells) + " |")
layer_table = "\n".join(rows)

pre_rows = []
for e in sorted(pre, key=lambda x: x["op"]):
    lay = e.get("layout") or ""
    note = "; ".join(e.get("notes") or [])
    src = e.get("src") or ""
    if src == "manual" and not note:
        note = "manual"
    pre_rows.append("| `%d` | `%s` | %s | %s | %s |" % (
        e["op"], e.get("handler") or "", src, ("`%s`" % lay) if lay else "—", note.replace("|", "\\|")))
pre_table = "\n".join(pre_rows)

vt_rows = []
for c in disp:
    base = c["vt"] == 0x1087744
    if base or c.get("s48") != 0x448120:
        vt_rows.append("| %s | `%08X` | `%s` | `%s` | `%08X` | `%08X` |" % (
            c["cls"].replace("CInterfaceLayer_", ""), c["vt"], c.get("s40_fn") or "-", c.get("s43_fn") or "-",
            c.get("s48") or 0, c.get("s50") or 0))
vt_table = "\n".join(vt_rows)

DOC = r"""# FreeStyleU (FSSB_TW_2013-04-16) — 協定與封包規格（伺服器重寫用）

本文件是 `FreeStyleU_DEVM.exe`（Hex-Rays 反編譯輸出 `FreeStyleU_DEVM.exe.c`）的逆向結果整理，
目標是讓一個以 **TypeScript 7.1 + Bun 1.4.5 + SQLite** 重寫的伺服器能與原版客戶端互通。
所有表格與工具都在 `.rev/`，本文件是規格索引；由 `.rev/make_doc.py` 從表檔產生。
**Server 開工請先讀 [SERVER_HANDOFF.md](SERVER_HANDOFF.md)**：含可信範圍、阻擋項、驗收門檻與一鍵稽核。
目前已有 [server/](server/README.md) 傳輸層與測試骨架，尚不能宣稱全協定完整或可直接公開部署。

驗證方式全部是靜態分析（沒有實機封包擷取）。文中標示：

* **已驗證** — 逐行／逐指令對照過反編譯碼或反組譯。
* **推論** — 由結構推得，未經實機確認；重寫時應以實機封包驗證。

---

## 1. 檔案索引

| 檔案 | 內容 |
|---|---|
| `SERVER_HANDOFF.md` | Server 開工門檻、方向契約、未決疑慮與里程碑驗收 |
| `.rev/audit_handoff.py` / `ref/handoff_audit.md` | 一鍵重跑參考測試、全表基準與文件一致性 |
| `.rev/c2h_opcodes.json` / `.txt` | **主表**：server → client，每筆以 `(cls, slot, op)` 為鍵，共 %(n_ops)d 筆（%(n_layout)d 筆有 layout） |
| `.rev/c2h_layouts.json` / `.txt` | 每個 handler 函式（%(n_lay)d 個，其中 %(n_lay_l)d 個有 layout）的整體 layout 與適用的 (class, opcode) |
| `.rev/dispatch_all.json` / `.txt` | 113 個 layer class 的 vtable 位址與 slot 40 / 43 的 opcode 分派表 |
| `.rev/sub_5ECE70.json` / `.txt` | 基底 pre-dispatcher `sub_5ECE70` 的 55 個 case |
| `.rev/c2h_forward_resolved.json` | 180 個「轉送」handler 解析後的目標 (layer, iop) 與 layout |
| `.rev/h2c_raw_walk2.json` / `.txt` | client → server：946 個送點（410 個 opcode）的欄位與長度 |
| `.rev/h2c_composer.txt` | client → server：經 composer 的 203 個送點（107 個 opcode） |
| `.rev/net_opcodes.json` | opcode → [(class, 送出方式)] 對照（%(n_net)d 個 opcode / %(n_net_pairs)d 組） |
| `.rev/layer_ids.json` | layer id 0–107 → class 名稱 |
| `.rev/ref/codec.ts` | 幀編解碼參考實作（已逐指令驗證） |
| `.rev/ref/layout.ts` | layout DSL 的 parser / reader / writer |
| `.rev/ref/codec_test.ts`, `layout_test.ts`, `layout_audit.ts` | 測試與全表稽核（稽核輸出存成 `layout_audit.txt`，§6.5 直接引用） |
| `.rev/ref/sem_struct_check.ts` | 欄位語意的獨立結構檢查（輸出存成 `sem_struct.txt`，§12.7 直接引用） |
| `.rev/*.py` | 產生上述表的工具（`c2h.py`, `c2hcase.py`, `c2hall.py`, `c2h_merge2.py`, `disp2.py`, `fwd_resolve.py`, `sub_5ECE70.py`, `add_5ECE70.py`, `h2c.py`, `rawwalk*.py`, `rev.py` …） |
| `.rev/c2h_field_sem.json` / `.txt` | **欄位語意表**（v19）：每個有 layout 的項目、每個欄位的角色 / 信心 / 證據（§12） |
| `.rev/verified_layouts.json` / `verified_layout_notes.md` | **v20 人工核對修正表**（獨立參考、不自動套用）：PopupRenameConfirm、CreateChar_PCBang、Login 1004（§12.8） |
| `.rev/check_verified_layouts.py` / `ref/verified_layout_test.ts` | 修正表來源指紋與 26 組合成 payload 測試 |
| `.rev/field_sem_notes.md` | 人工逐行核對的欄位語意紀錄（Room 8024、Lobby 7108 / 5002、PopupClub 1、ClubList 6446 …） |
| `.rev/sem.py` | 產生欄位語意表（需 `pefile`；`c2h.py` 的 `READ_LOG` hook） |
| `.rev/make_doc.py` | 由上述 JSON 重新產生本文件（`python3 .rev/make_doc.py`） |

重建整個表（**順序不能換**）：
`python3 .rev/c2hall.py && python3 .rev/fwd_resolve.py && python3 .rev/c2h_merge2.py && python3 .rev/sub_5ECE70.py && python3 .rev/add_5ECE70.py`（約 6–8 分鐘）。
`fwd_resolve.py` 讀的是 `c2h_layouts.json`，而它只由 `c2hall.py` 產生；先跑 `fwd_resolve.py` 的話
`c2h_forward_resolved.json` 會停在舊版（v16 重建時實際踩過）。
工具以自身檔案位置定位 repo（`HERE` / `ROOT`），可從任何目錄執行；`c2h_merge2.py` 需要 `pefile`（`pip install pefile`），
`rev.py dis` 另外需要 `capstone`；`idx.pkl` 不進版控，`python3 .rev/rev.py idx` 會重建。

表檔版本 **v17**（v16 的 loop 標記規則不變，見 §6.2 / §8.1）：

* `c2hcase.py` 改用依控制流程切 case 區塊的解析器：`case` 內的 `break` / `return` / `goto` 之後，不再把下一個 case 的程式碼算進來
  （3891 個 case 區塊中有 80 個與舊解析器不同）。Popup s40 的 0/1/2 原本被 op 1 的程式碼污染、3/4 是空的，現在
  1 = `u32×7 bytes[41] u32`（73 bytes）、2 = `u8 u8 {u8}x6`（8 bytes）、3/4/5/28 = `u32`、0 不讀 payload。
* `c2h.py` 的 `extract_follow` 接受 `Class::sub_XXXXXX(...)`（如 `CInterfaceLayer::sub_5EB290`），所以 s43 6420/6421/6422/6423/8432/8450/40003
  會經由 `sub_5EB290` → `vt[44]`/`[45]`/`[47]`/`[46]`/`[60]`/`[59]`/`[61]` 解析到各 class 的實作（111 筆由空變成有 layout）。
* `c2h.py` 把 copy 呼叫（`memcpy` / `memmove` / `strncpy`，含 `return memcpy(...)` 與 `x = memcpy(...)`）算成讀取；
  同一段 byte 若已被前面的欄位逐一描述過，copy 不再重複列出（if/else 兩臂複製同一段），而且 copy 不會遮掉之後的直接讀取。
* `c2h_merge2.py`：轉送函式若依 payload 內容在多個目標之間選擇（`0069F1C0`、`005FFB60`、`006D5020`、`00AF6220`），
  表中以 `alt: {…}` 列出各目標的 layout（Game / GamePractice s40 8、Lobby / Room s43 3004、ItemShop / Item s43 6080）；
  union 中序列與位移都相同的 part 只算一次。

**v18（欄位語意）**：表檔本身不變（仍是 v17c 的 4295 筆 / 3096 筆有 layout），新增的是欄位語意表
（§12）：`c2h.py` 的 `READ_LOG` hook + `sem.py`，以及 `.rev/field_sem_notes.md` 的人工核對。

**Server transport MVP**：新增 `server/`（Bun 1.4.5 + SQLite），包含有界緩衝、交握、keepalive、
背壓佇列與連線紀錄；未實作登入／遊戲，TypeScript 7.1.x 驗收仍受版本可取得性阻擋。

**v21（Server 開工前交接）**：修正 §9 的 key request 重複包幀與 C→S／S→C 路由方向，
將同層多群組警示數改為讀取獨立稽核結果；新增 `SERVER_HANDOFF.md` 與可重跑的交接稽核。
自動表與 v20 人工修正表仍維持各自範圍，不宣稱全協定無疑慮。

**v20（人工核對修正表）**：新增兩個案例的精確分支與動態位移、來源指紋及合成測試（§12.8）。
自動表仍保留 v17c／v19，未將人工修正直接覆寫成全表已驗證結果。

**v19（欄位語意校正）**：表檔（v17c）仍不變；`sem.py` 修正了四類問題，並新增獨立結構檢查：

* union 項目改為**每個 part 各自對應**（見 §12.1）；欄位分組鍵加入 loop 路徑與位移公式。
* `u8 count` / `u16 count` 不再被當成 4 bytes 的 count token。
* `count` 角色拆成「layout 群組的界限 / 其他迴圈界限 / 只有 callee 在用」；callee 證據一律標記。
* 文字位移（`*(a2 + 1)`、`a2[4]`）依 C 語意計算後用來交叉檢查；handler 自行推進 payload 游標時不計入。

相較 v16：4295 筆的鍵完全相同，149 筆 layout 改變（137 筆 s43、12 筆 s40；118 筆由空變成有 layout、31 筆是修正或多目標轉送的展開），
沒有任何一筆變空。`c2h_layouts.json` 有 layout 的 handler 977 → %(n_lay_l)d。

---

## 2. 傳輸層

### 2.1 `CTCPClient` 物件

單例 `dword_11FAA60`（第二條連線 `dword_11FAA68`）。

| 位移 | 用途 |
|---|---|
| `+4` | connected 旗標 |
| `+8` | socket |
| `+30` | 32 KiB ring buffer（`0x8000`） |
| `+32798` | read index（u16，& 0x7FFF） |
| `+32800` | 已收到但未取走的位元組數（u16） |
| `+32804` | recv 鎖 |
| `+32860` | `CTCPPacketCoder` |

| 函式 | 作用 |
|---|---|
| `sub_C6E600(num, len, buf)` → `sub_C72AF0` | 建幀、編碼、`WSASend`；回傳 `len+8` / `-2`（只送出部分）/ `-1`（WSA 失敗） |
| `sub_C6E650(a,b,c,d)` → `sub_C72940` | 18-byte 控制幀（見 2.3） |
| `sub_C6E5E0()` → `sub_C71FA0` | `recv` 進 ring：`this + ((fill+read) & 0x7FFF) + 30`；WSA 錯誤不是 10035/10054 → 寫 log 並 `sub_C728F0` 斷線 |
| `sub_C6E6D0(&status)` → `sub_C72DB0` | 從 `this+33248` 的 status 佇列（鎖 `this+32832`）取出一個 u16；唯一的推入點是 `sub_C72E70(this, 5)`（由 `sub_C728F0` 斷線時呼叫）→ **status 5 = 已斷線** |
| `sub_C6E6A0(&num,&len,buf)` → `sub_C72330` | 取出一幀並解碼；失敗 → `…_LogOut_DecodePacket_returns_Fail.log` + 斷線 |
| `sub_C6E5C0()` → `sub_C728F0` | 關 socket、`+4 = 0` |

### 2.2 幀格式

**明文幀**（交握階段，以及 coder 未啟用時）：

```
offset 0..3 : 0
offset 4..5 : opcode        (u16 LE)
offset 6..7 : payload length (u16 LE)
offset 8..  : payload
```
總長 `8 + len`，上限 `0x8000`。

**控制幀**（`sub_C72940`，固定 18 bytes，長度欄固定為 10）：

```
offset 0..3  : 0
offset 4..5  : num   (u16)   ← 例如 32118
offset 6..7  : 10    (u16)
offset 8..9  : a3    (u16)
offset 10..13: a4    (u32)
offset 14..17: a5    (u32)
```
之後與一般幀一樣經 coder 編碼後送出（以迴圈處理 partial send）。

**編碼幀**：8-byte 標頭經過位元組重排與 XOR，payload 以 4-byte 金鑰串流 XOR（見 2.4）。

### 2.3 交握（已驗證）

1. 客戶端 `sub_C72710(this, ip, port)`：`sub_C790A0(sock, 2, 1, 0, 0, 0, 1)` 設 socket 選項、清空 ring、`+4 = 1`、`sub_C79200`（`WSAConnect`），然後送出**明文**幀 `num = 10, len = 0`（hello）。
2. 伺服器回**明文**幀 `num = 11`，`len >= 16`：
   * `payload[3..6]` = `skey ^ 0x453AB2F9`
   * `payload[7..10]` = `ckey ^ 0x177EEA12`
   * （`payload[0..2]`、`payload[11..15]` 客戶端不讀，內容不拘；`sub_5C8D60` 給出這兩個常數）
3. 客戶端 `CTCPClient::ProcessCoderPacket`（`00C72F40`）：要求 `num == 11 && len >= 16`；算出 `skey`、`ckey`；
   `CTCPPacketCoder::InitializeInstance(this+32860, skey, ckey)`；啟用 coder；回**編碼**幀 `num = 12, len = 0`。
   失敗 → `…_LogOut_ProcessCoderPacket_returns_Fail.log` + 斷線。
4. 之後雙向皆為編碼幀。

其他保留 opcode：

| opcode | 方向 | 內容 |
|---|---|---|
| 10 | C→S | hello（明文，len 0） |
| 11 | S→C | key request（明文，len ≥ 16） |
| 12 | C→S | key reply（編碼，len 0） |
| 20000 | 雙向 | keepalive（len 0） |
| 32118 | C→S | 送出失敗回報（控制幀：`num`, `result`, `wsaerr`） |

### 2.4 Coder（已逐指令驗證）

`InitializeInstance` = `sub_C73420(skey)` + `sub_C73480(ckey)`。以下為 coder 物件內的位移：

```
+60  = skey
+52  = ckey
+24  = ((skey ^ 0x1DA2C7) << 25) | ((skey ^ 0x1DA2C7) >> 7)      (幀編解碼未使用)
M    = +84  = skey ^ ckey
A    = M ^ 0xAAAAAAAA
B    = M ^ 0x55555555

C→S 金鑰（客戶端 tx）            S→C 金鑰（客戶端 rx）
+92  = (A >> 5)  & 0xFF           +116 = (B >> 3) & 0xFF
+94  = (A >> 9)  & 0xFFFF         +118 = (B >> 7) & 0xFFFF
+100 = (A >> 17) & 0xFF           +120 = (B >> 2) & 0xFF
+104 = (A << 11) | (ckey >> 21)   +132 = (B << 27) | (skey >> 5)

序號計數器初值： +140 (tx) = (M & 0xFFF) ^ 0xCCC      +144 (rx) = M & 0xFFF
遞增量（每幀之後）：
  tx: +92 += 5;  +94 += 1;  +100 += 9;  +104 += 1023   （同時各增量 +1）
  rx: +116 += 31; +118 += 12; +120 += 3; +132 += 11
```
所有運算在各自寬度（u8 / u16 / u32）內回繞。

**C→S 幀（`sub_C78BA0`，伺服器要解的就是這個）**

```
tag = (++txSeq) ^ M            (u32)
klo = +94 & 0xFF,  khi = +94 >> 8

byte0 = tag & 0xFF
byte1 = opcode_lo ^ klo
byte2 = (tag >> 16) & 0xFF
byte3 = (tag >> 8) & 0xFF
byte4 = len_hi ^ khi
byte5 = (tag >> 24) & 0xFF
byte6 = opcode_hi ^ khi
byte7 = len_lo ^ klo
```
payload（`len` bytes）：每 8 bytes 兩個 u32 都 XOR `+104`；剩 4 bytes 一個 u32 XOR `+104`；
尾端 1 byte XOR `+92`、2 bytes XOR `+94`（u16）、3 bytes 前 2 bytes XOR `+94`、第 3 byte XOR `+100`。
編完後更新金鑰。沒有 payload 的幀（`len == 0`）只做標頭。

伺服器側對應：

```
opcode  = ((byte1 ^ klo) | ((byte6 ^ khi) << 8))
length  = ((byte7 ^ klo) | ((byte4 ^ khi) << 8))        → 總長 = length + 8
tag     = byte0 | byte3 << 8 | byte2 << 16 | byte5 << 24
```

**S→C 幀（`sub_C78740` 的逆向，伺服器要送的就是這個）**

```
tag = (++rxSeq) ^ M            (u32)
byte0 = opcode_hi ^ khi
byte1 = (tag >> 16) & 0xFF
byte2 = len_lo ^ klo
byte3 = tag & 0xFF
byte4 = len_hi ^ khi
byte5 = (tag >> 24) & 0xFF
byte6 = opcode_lo ^ klo
byte7 = (tag >> 8) & 0xFF
```
payload XOR 用 `+132` / `+116` / `+118` / `+120`，規則同上。

客戶端收到 S→C 幀時的檢查（`sub_C78E50`）：`++rxSeq == M ^ tag`，否則寫
`…_LogOut_CheckTag_Failed.log` 並斷線。**客戶端第一個 S→C 編碼幀的 tag 必須是 `((M & 0xFFF) + 1) ^ M`。**

> 伺服器自己的「C→S tag 計數器」初值無法從客戶端觀察；`codec.ts` 假設它與客戶端 tx 相同
> （`(M & 0xFFF) ^ 0xCCC`，逐幀先加 1）。若實機不符，應保留去識別的證據並重新核對計數器與編碼順序。
> **目前 Server 遇 tag 錯誤即終止並丟棄 coder，不放寬檢查、不嘗試重新同步**；tag 不參與 payload XOR 並不表示跳幀後狀態仍正確。

**長度窺探**（收資料時不必先解碼就能知道一幀多長）：

```
C→S: total = ((byte7 ^ klo) | ((byte4 ^ khi) << 8)) + 8
S→C: total = ((byte2 ^ klo) | ((byte4 ^ khi) << 8)) + 8      (sub_C78660)
明文: total = (byte6 | byte7 << 8) + 8
```
`sub_C78660` 在 coded 模式下若 `length > available - 8` 回傳 `-1`（資料還不夠）。

參考實作：`.rev/ref/codec.ts`（`encodeFromClient` / `decodeFromClient` / `encodeToClient` / `decodeFromServer` /
`peekFromClient` / `peekFromServer` / `plainFrame` / `keyRequest` / `parseKeyRequest`）。
`codec_test.ts` 與 `coder_ref.py` 對同一組金鑰（skey `0x11223344`、ckey `0x55667788`）輸出逐 byte 相同。

---

## 3. 應用層

### 3.1 5-byte 標頭（**只用在 P2P / plugin 路徑，以及第二條連線的 9004 幀內**；已驗證）

```
byte 0    : checksum = (byte1 + byte2 + … + byte[total-1]) & 0xFF
byte 1..2 : opcode (u16 LE)
byte 3..4 : payload length (u16 LE) = total - 5
byte 5..  : payload
```

* `CPacketComposer`：`sub_C6F480(this, num)`（`+16388 = 5`、`+4 = 0`、`+5..6 = num`、`+7..8 = 0`）→ `sub_C6F530`（附加）→
  `sub_C6F4C0`（`+7..8 = total - 5`、`+4 = checksum`）；`sub_C6F920` 取總長。
* `CPacketDecomposer`（ctor `00C6EDA0`：緩衝 `+4` 0x4000 bytes、`+16396` 16 bytes；`00C6EE00`：由 composer 複製一份並
  `sub_C6EEB0` 拆標頭）：`sub_C6EF10(this, src, len)` 檢查 `len <= 0x4000`、`len >= 5`、checksum；
  `sub_C6EFF0` 取 opcode、`sub_C6F020` 取 `len + 5`。
* 使用者（都先 `sub_C6F4C0` 產生 checksum 與長度，再把整個 composer 緩衝交出去）：
  * `sub_A1A8D0(this, composer, 1)`：守衛 `sub_A01000(dword_11B5ED8) != 2 && (dword_11B687C == 0 || *(state+6744) == 0)`；
    `*(state+4740) & 0x2F` 或 `dword_11B69B0 == 1`（設定檔 `TestMode=1`，由 `sub_727290` 寫入）→ `vt[11]` 物件 → `vt[10](obj, 0)` →
    `sub_A4BDA0(composer)`；否則 → `sub_808D30()`（`FSGameStartProcessMgr` 單例 `byte_11B1930`）→
    `sub_AEEFE0(mgr, buf, size, 1)`：`mgr+524` 物件的 `vt[1]` 取得實際物件 → `vt[7](obj, buf, size, 1)`；
    `mgr+464 != 0` 時另存一份到 `sub_AEAFC0(mgr+60, 6, buf, size)`。
  * `sub_A57890(this, composer, 1)`：`v11 = vt[23](*(this+80))`；`*(v11+4740) & 0x2F != 0` → `vt[11]` 物件 → `vt[10](obj, 2)` →
    複製成 decomposer → `vt[63](obj2, opcode, decomposer)`；否則 `dword_11B69B0 == 1` → `vt[10](obj, 3)`，
    且 `*(v11+4740) == 16` 才 `vt[63]`；都不成立 → `sub_AEEE60(mgr, buf, size, 1)`（`mgr+524` 物件 `vt[2]` → `vt[2]`；
    `mgr+464 != 0` → `sub_AEAFC0(mgr+168, 6, …)`）。這裡**沒有** `vt[252]` / `vt[40]`。
  * `sub_A57A80(this, a2, composer, a4, flag)`：`sub_AEEF20(mgr, a2, buf, size, flag)`（`mgr+524` 物件 `vt[2]` → `vt[3]`；
    `*(a2+4) == 0 && mgr+464 != 0` 才記錄到 `sub_AEAFC0(mgr+168, 6, …)`）→ `*(this+168) = GetTickCount()` →
    另組一包 `sub_C6F480(20006)` + 3× `sub_C6F800` → `sub_C6F4C0` → `sub_AEEF20`。
  * `sub_B0BD80(this, flag, composer)`（需 `this+16/4/8 != 0`）：`sub_B0E060`（opcode 1021 的速率限制：`this+100` 起 12×12 個
    4-byte cell `{char, u8, s16 counter}`；cell 相符且 counter < 6 → 丟棄並 +1，否則 counter < 6 → `/= 2`、否則歸 0，
    更新 cell 後放行）→ `sub_C6E8E0(9004, len+5, {u8 flag; u32 GetTickCount(); composer 緩衝})`。
    `sub_C6E8E0` = `sub_C72AF0(dword_11FAA68, …)`：在**第二條連線**上用一般幀格式送出，沒有第二條連線回 `-1`。
    所以 9004 幀的 payload = `u8 flag; u32 tick; [5-byte 標頭 + payload]`；9009 是空 payload（`sub_B0BE50`）。
    呼叫端 `00A15760` 以 `dword_11B687C != 0` 守衛，而這個全域在反編譯碼裡只有讀取、沒有寫入（推論：實機上為 0）。
  * 接收：`sub_A01D10`（plugin 的收送佇列 `this+544`，每筆 16 bytes；`this+532` / `this+548` 是讀寫索引）以
    `sub_C6EF10` 驗證收到的緩衝，通過後 `sub_C6EEB0` 拆標頭；opcode 取自佇列項目（`*a3`），不是 decomposer。
* **TCP 路徑沒有這個標頭**：`sub_C6E600(num, len, buf)` 送的是純欄位緩衝（例如 `sub_645E70` 直接把 `u16 subop …` 放進
  stack buffer）；handler 收到的第 3 個參數就是解碼後的 payload（`sub_C72330` 末尾 `*a3 -= 8`），opcode 就是幀的 `num`。

### 3.2 收送迴圈（pump）`005E77E0`（slot 50）

```
需要 *(this + 148) != 0
loop:
    while sub_C6E6D0(&status) != 0:           (status 佇列)
        若 status == 5（已斷線）→ vt[220](this); *(this+148) = 0; return
    sub_C6E5E0()                              (select + recv 進 ring)
    每幀: sub_C6E6A0(&num, &len, buf)
        num == 20000  → *(this+156) = timeGetTime()          (keepalive 時間戳)
        否則          → *(this+160) = 0
                         sub_5ECE70(this, num, buf, len)     (pre-dispatcher，見 4.2)
                         vt[43](this, (u16)num, buf, (u16)len)
                         若 *(this+160) != 0 → 離開
    keepalive 計時器 *(this+152)：20 秒
    死線偵測：*(this+156) != 0 && now > *(this+156) + 120000 && now > *(this+152) + 10000
              → sub_C6E5C0() + log "%%s : SYS_CHECK_ALIVE TCPClientDisconnected!"
```

---

## 4. Layer / class 模型

### 4.1 vtable slots

基底 vtable `01087744`（`CInterfaceLayer`）：

| slot | 位址 | 用途 |
|---|---|---|
| 11 | `00C39720` | 取得 layer 物件 |
| 36 | `00602C40` | `sub_5ECE70` case 8805 的目標 |
| 40 | `00FE0D9C`（purecall） | opcode handler `(this, iop, payload, len)` |
| 41 | `005E6EB0` | |
| 43 | `00FE0D9C`（purecall） | pump 呼叫的 opcode handler |
| 44 | `005F25D0` | |
| 48 | `00448120` | layer 專屬 handler（部分 class 覆寫） |
| 49 | `005EC880` | `sub_5ECE70` case 6084 的目標 |
| 50 | `005E77E0` | pump |
| 52 / 53 | `00FE0D9C`（purecall） | |
| 55 | `005E96A0` | |
| 64 | `00603290` | |

slot 48 有覆寫的 class：

| class | vtable | s40 handler | s43 handler | s48 | s50 |
|---|---|---|---|---|---|
%(vt_table)s

完整的 113 個 class（含各 class 的 s40 / s43 分派表）見 `.rev/dispatch_all.txt`：
s40 共 %(n_disp40)d 個 (class, opcode) 項、s43 共 %(n_disp43)d 項。

UI 轉送路徑：`vt[40](vt[11](vt[11](*(this + 36)), layer_id), iop, payload, len)`。

### 4.2 Layer id（0–107）

| id | class | id | class | id | class |
|---|---|---|---|---|---|
%(layer_table)s

### 4.3 `sub_5ECE70` — 基底 pre-dispatcher（55 個 case）

* 在 `a2 > 0x1A65` 處分成兩段；**不是**任何 class 的 vtable slot。
* 呼叫者：
  * 基底 pump `005E77E0`（所有 class）。
  * `00A28430`（Game / GamePlayGround / GamePractice 的 logic pump）：opcodes 1500–1503、3514、6758、6760、8805、9303、9450、
    15005、15006、15010 → 依序取 layer 5 / 52 / 60，第一個 `sub_5F7F20(obj) != 0` 的物件呼叫 `sub_5ECE70`。
  * `00A60CD0`（`CLogicLayer_VSLobby::sub_A5E4E0` 的 pump）→ `00A70070`：opcodes 15005 / 15006 → layer 62（VSLobby）。
  * `00A879E0`（VSLobby s43 handler）、`00ADC410`（Mission s43 handler）：先 `sub_5EB290` 再 `sub_5ECE70`。

| opcode | handler | 來源 | layout | 備註 |
|---|---|---|---|---|
%(pre_table)s

---

## 5. C2H（server → client）opcode 表

### 5.1 `c2h_opcodes.json` 欄位

| 欄位 | 意義 |
|---|---|
| `cls` | `CInterfaceLayer_*` class 名稱 |
| `slot` | `s40`（slot 40）或 `s43`（slot 43） |
| `op` | opcode（字串；`"default"` 表示走 default / else 路徑） |
| `kind` | `case` / `if` / `default` / `sub`（轉送）/ `pre`（`sub_5ECE70`） |
| `handler` | 處理函式（`sub_XXXXXX`），可為空 |
| `cond` | 這個分支是否受 client 狀態守衛 |
| `via` | sub-dispatch 的中繼函式 |
| `layout` | payload layout（DSL，見 §6）；空字串 = 提取器未記錄 payload 讀取，不是零長證明 |
| `total` | 固定長度（bytes）；`null` = 變長或未定 |
| `conf` | `high` / `med`（`med` = union、state-dependent、if/else 替代） |
| `how` | 這個 layout 是怎麼得到的 |
| `parts` | 組成 union 的各部分（含來源說明） |
| `notes` | 警告 / 補充 |
| `alts` | if/else 替代 layout（含條件標籤） |

### 5.2 統計

* 共 %(n_ops)d 筆：s40 %(s40_n)d 筆（%(s40_l)d 有 layout）、s43 %(s43_n)d 筆（%(s43_l)d 有 layout）。
* 涉及 %(n_classes)d 個 class、%(n_handlers)d 個 handler；`default` 路徑 %(n_default)d 筆；state-guarded %(n_cond)d 筆。
* 信心度：%(conf)s。
* `how` 分布：%(how_dist)s。
* s40 的 opcode 範圍 %(s40_min)d … %(s40_max)d（%(s40_ops)d 個不同值）；s43 為 %(s43_min)d … %(s43_max)d（%(s43_ops)d 個）。
  s40 的 `-1` 不是網路 opcode：MyItemShop s40 的 `case -1`（`0073F650`）是 layer 內部以 `iop = -1` 呼叫的初始化路徑——不讀 payload，
  client 以自身狀態組出 27 bytes（`u32 1; u32 state[+45]; u32 state[+49]; bytes[15]`）轉給 layer 40（PopupRename）的 slot 40；
  表中該筆的 `handler = memcpy` 是提取器誤植。
* 帶註解（`base | note`）%(n_ann)d 筆、`a || b` 替代 %(n_alt)d 筆、`x!=-1` 鏈 %(n_sentinel)d 筆（全部是 s43 6070）。
* `c2h_forward_resolved.json`：%(n_fwd)d 個轉送 handler，%(n_fwd_layout)d 個有 layout
  （刻意留空：VSLobby 998、Game 58、Game 28、Loading 4）。
* 多目標轉送（layout 帶 `alt: {… op …}`）%(n_multi)d 筆：Game / GamePractice s40 8、Lobby / Room s43 3004、ItemShop / Item s43 6080（見 §8）。

### 5.3 其他表

* `c2h_layouts.txt`：每個 handler 一行，`ADDR ops=… [class/slot;…] via …`，下一行是整個函式的 layout。
  用來回答「這個 handler 在不同 class / opcode 下讀了什麼」。
* `dispatch_all.txt`：`### class vt=… s40=…(n) s43=…(n) s48=… s50=…` + `[s40] handler` / `[s43] handler`。
* `net_opcodes.json`：`opcode → [[class, 送出方式], …]`（%(n_net)d 個 opcode、%(n_net_pairs)d 組、88 個 class）。

---

## 6. Layout DSL

### 6.1 語法

```
u8 u16 u32 u64 u128 f32 str      little-endian 純量；str = NUL 結尾字串
bytes[n]                         n 個原始 byte（n 可以是符號運算式，如 bytes[v203]）
pad[n]                           n 個被消耗但型別未知的 byte
subop                            具名 u8（payload 內 switch 的 sub-opcode）
{ … }xN                          群組重複 N 次
{ … }x?                          重複到 payload 用完為止（v16 起只剩 2 筆，見 §8）
{ … }xcount                      次數 = 群組前名為 count 的純量（否則群組前最後一個純量；
                                 群組前若沒有純量，則群組內第一個純量是次數）
{ … }xvNN / xnN                  次數優先取同名純量，沒有才回退到群組前最後一個純量（NN 為區域變數）
{ … }xvNN~M                      次數 = min(該純量, M)
{ … }x!=-1                       -1 結尾的鏈（見 6.2）
{ … }x~ / x~N                    界限不是「群組前最後一個純量」（成員 / client state / 更早讀入的欄位），
                                 需人工判讀（§8.1）；reader 當成「到 payload 用完」
…xLABEL#K                        同一層第 K 個同名群組（#K 忽略）
base | note                      註解（依值而異的尾段、sub-op 變體）
a || b || c                      整個 layout 的替代版本
u32 subop; subop0: …; subop1: …  sub-opcode 變體（以第一個 `;` 之後為註解）
[u32 if flag==1]                 條件欄位（reader 不支援，會警告）
```

### 6.2 Loop label 的意義

| label | 意義 |
|---|---|
| `N` | 固定次數 |
| `vN` | 優先取名為 `vN` 的純量，沒有才回退到群組前最後讀到的純量 |
| `vN.idx` | 同上；`idx` 是迴圈計數器變數（僅供對照） |
| `count` | 界限 = 名為 `count` 的純量 |
| `nN` | 界限 = 名為 `nN` 的純量 |
| `X~N` | `min(X, N)` |
| `?` | 界限未證明；reader 讀到 payload 用完（上限）。v16 起只剩 2 筆，都是 sub-op 2 的條件讀取 |
| `~` / `~N` | 界限不是群組前的純量，需人工判讀（§8.1 有 v16 的判讀結果） |
| `!=-1` | `while (v != -1)`：群組前的純量是第一個 link，**每筆記錄最後一個純量是下一個 link**，`-1`（全 1）結束 |
| `outer/inner` | 巢狀路徑 |

`x!=-1` 的兩種情況（表中的 `notes` 會標明）：

* 已驗證「link 是記錄最後一個欄位」：Channel / CreateChar_2 / MyItemShop / SpecialClothesShop 的 s43 6070。
* link 在記錄中間、之後的欄位依 link 值而定（layout 為上限）：Item / ItemShop 的 s43 6070。

### 6.3 巢狀規則（`layout.ts` 的 `nestLevel`）

提取器把巢狀迴圈寫成同層的連續群組；`nestLevel` 重建兩種已驗證的形狀，其餘一律警告：

* **R1**：G2 緊接 G1，兩者界限都是變數，且 G2 的界限純量是 G1 body 的最後一個元素 → G2 是 G1 的尾段。
  鏈可任意深（ItemPopup 10 = `x~` > `xcount` > `xv12`）。
* **R2**：群組的 label 與同層較早的群組相同，且中間只有群組 → 它是該迴圈 body 的後續段落。
  這種群組是 **fragment**：每次父迴圈迭代只讀一次，不是讀 `bound` 次。中間的群組也一併移入該迴圈 body。
* 其他「同層多於一個群組」→ `warnings`（%(n_multi_group)d 筆 layout，需要人工判讀）。

### 6.4 Reader 語意（`.rev/ref/layout.ts`）

* `parseLayout(src)` → `{ base, annotation, alternatives, warnings }`。
* `readLayout(payload, parsed)` → `{ values, warnings, complete }`；payload 比 layout 短時回報警告而非丟例外。
* `writeLayout(values, parsed)` 反向。
* 符號長度 `bytes[expr]` 讀成「payload 剩餘全部」（警告）。
* `x?` / `x~` 每次迭代失敗（RangeError）就回捲並停止——兩者的界限都不是 payload 欄位，reader 一律讀到 payload 用完。
* `x!=-1`：先取群組前的純量當 link；每次迭代讀完整個 body，body 最後一個純量是下一個 link；link 為全 1 時停止。

### 6.5 全表稽核（`node --experimental-strip-types .rev/ref/layout_audit.ts`）

```
%(audit)s
```

---

## 7. H2C（client → server）

* `h2c_raw_walk2`：%(n_h2c_sites)d 個送點、%(n_h2c_ops)d 個 opcode；%(n_h2c_fields)d 個送點有欄位、%(n_h2c_total)d 個送點長度已知、
  %(n_h2c_empty)d 個送點不寫 payload。161 個 opcode 出現在多個送點，其中 %(n_h2c_multi)d 個有超過一種 layout
  （6069：30 個送點 / 10 種；6038：27 / 3；1003、1023：9 / 3；5001：8 / 6）。
* 44 個送點長度非常數（43 個 `len-unknown` + 1 個 `no-base-decl`），24 個 opcode；
  多半是變長尾段（`bytes[v7+1]`、`bytes[strlen]`、`bytes[Size]`、`{…}x?`），後面常跟著 `pad[~8192]` 殘留。
* `h2c_composer.txt`：經 composer 的送點（203 個，107 個 opcode），列出各參數型別與來源變數。
* **6038 builder** `sub_645E70(name, subop, a3, a4)`（已驗證）：
  `u16 subop; [u32 a3 if subop ∈ {1,5,10}]; bytes[15] name; [u32 a4 if subop ∈ {1,10}]`
  → 長度 17（其他）/ 21（subop 5）/ 25（subop 1、10）。

---

## 8. 特殊案例（已逐一對照）

| 項目 | 結論 |
|---|---|
| Tournament 分流 | 共用分派 `sub_5EB290`（不是 vtable slot；由各 class 的 s43 handler 直接呼叫，TOTournamentWholeList 的 slot 43 也會先呼叫它）：8362/8363/8365/8367/8370/8372/8375/8385/8388/8390/8392/8394/8395/8397/8398/8399/8400/8401/8407/8410/8414/8416/8417/8418/8421/8422/8424/8426/10022 與 5002、8066 → `sub_5EB9C0`；8281 → slot 56；6420/6421/6422/6423 → slot 44/45/47/46；8432 → slot 60、8450 → slot 59、40003 → slot 61、6171 → slot 51；其餘 opcode 直接對應 handler（見表）。`sub_5EB9C0`：`v8 = vt[11](vt[11](*(this+36)), 76)`；`sub_5F7F20(v8) != 0`（= `*(v8+148) != 0`）→ `vt[43](v8, …)`；否則 `a2 == 8370` → 建 layer（`vt[9](vt[11](*(this+36)), 1)`、`sub_8A3420(v8, *(this+36))`、`*(v8+164) = this`、`sub_595DF0`、`sub_C3BFC0(0)`）再 `vt[43]`；否則 `sub_8A9360(v8, a2, a3, a4)`（需 `*(sub_603770()+4) != 0`）：8367 `8AB4C0`、8372 `vt[57]`（Tournament `008AE5E0`，`u32`）、8388 `8AAB50`、8390 `8ABE40`、8392 `8AC0C0`、8394 `8AC5F0`、8398 `8AD2A0`、8399 `8AD490`、8400 `8AC830`、8401 `8ACDF0`、8421 `8B3380`（layout 見 `c2h_forward_resolved.json`） |
| TOTournamentWholeList s43（`008C8540`） | slot 43（vtable `0x10A6EEC`）。開頭無條件呼叫 `sub_5EB290`，再處理自己的 switch：8280 `8C8A80`、8372 `8CD470`（`u32`；`*(state+6604) = 0`；值 1 → command 3/1，值 0 → command 3/5/1 + `sub_805F10(layer3, 1)`）、8401 `8CD750`（`u32 u32` → `vt[160](obj, 27, {a2[0], a2[1]}, 8)`、`sub_805F10(obj, 4)`、`*(this+160) = 1`、`sub_7218A0()+226/+227 = 1`）、8404 `8CEE80`、8602 `8C2090(sub_7218A0(), …)`、8603 `8C2230`+`8CE5A0`、8604 `8C2410`、8605 `8C1F90`+`8CE4E0`、8606 `8CF350`、8614 `8CF820`、8615 `8C24B0`+`8CE9A0`、10022 `8CE1C0`；`a2 <= 8070`：8070 `B0DE60`、7301 `B0D220`、8066 `8CFD80`、7112 `779C80`、6146 `8CD680`、6835 `B0D500` / 6030 `B0D6D0`（受 `state+6744 != 0` 守衛）、6144 `8CC6C0`、6142 `8CD6E0`、6017 `B0BE80`、4010 `B0CDE0`、5002 `8CD9D0`、5061 `8CD3C0`。8372 **不是** slot 57：這個 class 的 slot 57（`005EBB40`）是空函式。Tournament 的 slot 43（`008A9510`）沒有呼叫 `sub_5EB290`。`008C8540` 會再進一次 `sub_5EB290` → `sub_5EB9C0`，而後者會重新向 manager 取 `vt[11](vt[11](*(this+36)), 76)`；靜態分析無法確認第二次取到的是不是同一個物件 |
| PopupMailBox | `sub_459720` / `sub_459A20` → layer 36：`vt[44]` → `vt[44]` → `vt[160](obj, 0\|1, a2, a3)` |
| s43 8367 | `u32×5 {u32 u32 u32 bytes[33] u32 u32 u32 {u32 bytes[15]}xv17 u32}xv28` |
| s43 8602（`008C2090`，已驗證） | `u16 {u16 bytes[33] u16 count {u16 bytes[15]}xcount}xv8`：外層次數是開頭的 u16（`v8 = *a2; for (i = 0; i < v8; …)`；v15 標成 `x?`，v16 已改為 `xv8`）。內層 `count` 寫入 `this+1` 物件的 `+34`，內層每筆 18 bytes 寫入 `+36` 指向的陣列 |
| s43 6030 | `u32 {bytes[15] u8 u8 u32×5 {u32}x14 u32×5}xv29 u32`（`00B0D6D0`）；Lobby / Room / VSLobby / ClubLobby 有「兩個 user block」的變體，需人工重排 |
| ItemPopup s40 10（`006B5990`） | `u32×5 pad[4] u32 {u32 u16 count {u16 u32 {u32 u16 u16 u16 u32}xv12}xcount}x~`；`pad[4]` 是 `this+608` 的守衛值（≠ -1、≠ 3），外層界限就是群組前那個 u32（存進 `this+644`，因 `this+1700 == 0`），應讀成 `xcount`。`x~` 是因為界限以成員形式每圈重讀（見 §8.1） |
| s43 6070（6 個 class） | `-1` 結尾的鏈，見 6.2；Channel / CreateChar_2 另有 `v52 ∈ {11,12}` 時多一個 u32 |
| s43 5002（Lobby / Tournament / TournamentWholeList） | `u32 type; u8 flag; [u32 if type == 5]; bytes[15] name; u32 color; str text`（`sub_70C350`，已驗證）。v16 表中出現 `v37` 與 `v60` 兩份等價註解，v17 起只留一份（另一個 part 的名稱仍列在 `how`） |
| s43 3502（Lobby） | `u32 subop;` subop0：`u32`；subop1：`u32 bytes[15] u32 u32 u32 u8 u32 u32 u32 u8 u32 u32 u32 bytes[15] u32` |
| GamePractice s40 36 | `u16 flag [u32 if flag==1] u16 u16 u16 n1 {bytes[15] u16x6}xn1 u16 n2 {bytes[15] u16x6}xn2 [if flag!=0: … ] u16x5 {u16x5}x4`（條件欄位 reader 不支援） |
| opcode 999 | `a2 > 900 && a2 != 999` 直接 return；999 讀 `*a3`（u8）後 `PostMessageA(hwnd, 0x10, 0, 0)`（關視窗），受 `*a3 != 0` 或 `*(this+148) != 0` 守衛。表中 `pad[1]` 與 `u8` 等價；GroupBattleList / UserList / IDCheck 不讀 payload |
| state-guarded | `008C8540`：8070→`B0DE60`、7301→`B0D220`、7112→`779C80`、6835/6030→`B0D500`/`B0D6D0`；`sub_7FF510`（Result s40）case 3/4/5 受 `*((_BYTE*)v30+148) != 0` 守衛，default 只在 `a2 == 8` 時讀 `u32 u32` |
| UserListClub s40 0（`00607560`） | `u32` sub-opcode：0 無 payload；1 `bytes[15] u32×4 u8 u32 u32 u32 u8 u32 u32`；2 `bytes[15]`，且只有當名字在清單中才讀 `u32 u32 u8`；3 `bytes[15]` |
| PopupClub s40 1（`00790710`） | `u8 {bytes[15] u8 u8 u8 u8 u16}xv9`（表中的 `xv9` 即開頭的 u8；`sub_5ECE70` 的 9366 轉送版為 `u8 count {u8 u32 u32}xcount`） |
| ClubLobby s43 3004（sub-opcode 版） | 開頭 `u32` 是 sub-opcode：0 不再讀；1 `bytes[15] u32 u32 u32 u8 u32 u32 u32 u8 u32 u32`；2 `bytes[15] {u32 u32 u8}x?`（只有當 15-byte 名字與本機項目相同才讀）；3 `bytes[15]`。括號前的 base 欄位是提取器保留的 union 上限，實作請用 `sub N:` 變體 |
| Lobby s40 0（`006F1310`） | `bytes[15]`（頻道名稱）；Lobby s43 8362 `u32×5 {u32×6 bytes[33]}xv18`、8370 `u32×7 bytes[33] bytes[17]`；ClubLobby s43 3012 `u32 bytes[33] u32 u16 {u16 u16}x5` |
| MyCoachCard s43 6807 | `u32 {u32 u32 {u32 u32 u8}xv22}xv21.0` |
| PopupRelax s40 0 | `u32 u32 {u32 u32 u32 u32 u32 bytes[15]}xv44.51 {…}xv44.51#2 bytes[15] u32`（兩段同界限群組，需人工判讀是否同一個迴圈） |
| Result s40 1（`007FF510`） | `u16 u32 u16 u16 bytes[33]×3 u16 u16 {bytes[15] u16×6}xv58 bytes[33] u16 {bytes[15] u16×6}xv60 … u32 u32 u32 u8 u32 u32 u32 u32 {u16 u16}xv44 bytes[15]×2`（表中有 partial overlap 註記） |
| PopupPresent s40 0（`007B7CF0`） | `u32×3 u8 u32×6 count {u32×5}xcount u32 u8 {{u8 u32 u32}xv20}x~ {u8 u32 {u32 u32 u16 count {u16 u32 {u32 u16 u16 u16 u32}xv27}xcount}xv12}xv20`；`x~` 的實際界限是前面的 `count`（存進 `this+248`），應讀成 `xcount`（見 §8.1） |
| AllUserPaper s43 8430 | `{u32 bytes[15]}x3 u32 u32 {u32}xv14`（`fixed group x3 followed by xv14` 警告的來源） |
| Popup s40（`00782BA0`） | 0：不讀 payload；1：`u32×7 bytes[41] u32`（73 bytes，if/else 兩臂讀同一段）；2：`u8 u8 {u8}x6`（8 bytes）；3 / 4 / 5 / 28：`u32`（4 bytes）。v16 的 0/1/2 被 op 1 的程式碼污染、3/4 是空的，v17 已修正 |
| s43 6420–6423 / 8432 / 8450 / 40003 | 經 `sub_5EB290` 轉到 vtable slot：6420 → `vt[44]`、6421 → `vt[45]`、6422 → `vt[47]`、6423 → `vt[46]`、8432 → `vt[60]`、8450 → `vt[59]`、40003 → `vt[61]`。基底實作：`005F25D0` = `u32 bytes[17] u32 u8 bytes[15] u8 u8 u8 u8 {bytes[15] u8 u8 u8 u32 u8}xv13`、`005F2910` = `bytes[15] u8 u8 u8 u32 u8`、`005F2CE0` = `u8`、`005F2B60` = `bytes[15]`；各 class 的 override 直接看表（ClubList / ClubLobby / Lobby / MyClub） |
| 多目標轉送 | `0069F1C0`（Game / GamePractice s40 8）→ Result s40 1 或 2（依 payload 內容）；`005FFB60`（Lobby / Room s43 3004）→ Invite s40 1 或 UserList s40 1；`006D5020`（ItemShop s43 6080）→ PopupBuyMultiStatItem 10033 / ItemPopup 0 / PopupPresentMultiStatItem 10035 / PopupPresent 0；`00AF6220`（Item s43 6080）→ ItemPopup 0 / PopupPresent 0。表中以 `alt: {…}` 列出；Result s40 1/2 的目標本身是手工描述（flag 相依），註記裡會附上 |
| 其他已核對 | MyClub s43 6504 `u16 u16 u16 u8 {bytes[15] u32 u8}x6`；Lobby s43 8362 `u32×5 {u32×6 bytes[33]}xv18`、8370 `u32×7 bytes[33] bytes[17]`；ClubLobby s43 3012 `u32 bytes[33] u32 u16 {u16 u16}x5`；Tournament s43 8066 `u32 u32 u32 u128 u16 u32`（34 bytes） |
| 需人工重排 | 6068（ClubLobby / Item / ItemShop / Lobby）、6354（Lobby / RandomCardShop）、6106（SkillShop）、6779（SpecialClothesShop）、PopupCreate s40 0、MatchRecord s40 0 |

### 8.1 `x~` 的人工判讀（v16）

v16 把 94 個 `x?` 標成 `x~`，每一個都附上 `notes`。下表是逐一讀過反編譯碼後的結論；「實際界限」是重寫伺服器時要用的值，
`x~` 本身只提醒「界限不是群組前最後一個純量」。同一個 handler 被多個 class 轉送時只列一次。

| 項目 | 表中 | 實際界限 |
|---|---|---|
| 6039（16 個 class：ClubList / ClubLobby / ClubManage / CoachCardShop / Item / ItemShop / Lobby / MyClub / MyCoachCard / MyItemShop / MySkillShop / RandomCardShop / Rank / Room / SkillShop / SpecialClothesShop）與 UserInfo s40 0（`00870320`） | `v41 == 1` / `v41 == 10` 分支的 `{u32 u32}x~`、`{u32 u32}x~#2` | **不在這個封包裡**：`sub_7E7A10(mgr)` / `sub_7E7AE0(mgr)` = 第一個 `*(obj+48) != 0` 的物件的 `+164` / `+168`，是 client 端由先前封包算出的清單長度（`v41 == 1` 用 `v7` / `v11`，`v41 == 10` 用 `v18` / `v22`） |
| Room s43 6158（`007D4820`） | `{u32}x~`、`{u32}x~#2` | 同上（`sub_7E7A10` / `sub_7E7AE0`） |
| ItemPopup s40 10（`006B5990`）與 5 個轉送 s43 5061（MyItemShop `00741C20` / Room `0080F3E0` / TournamentMatchList `008BD280` / TOTournamentWholeList `008CD3C0` / VSLobby `00A89DE0` → layer 17 iop 10） | 最外層 `x~` | 群組前那個 u32（存進 `this + 332*team + 644`；`006B5990` 因 `this+1700 == 0` 就是 `this+644`）→ `xcount` |
| ItemPopup s40 14（`006B53D0`） | 最外層 `x~` | 同上（`this+1700 = v13 - 1`，負值夾成 0）→ `xcount` |
| 8605（`008C1F90`；TOTournamentWholeList / TournamentMatchList / VSLobby） | `{u16 bytes[15]}x~` | 群組前那個 u16（存進 `this+88`）→ `xcount` |
| ItemPopup s40 0（`006B5DB0`）與 4 個轉送 s43 6080（Channel `00621A30` / CreateChar_2 `00666CA0` / CreateChar_Special2 `00675FB0` / SpecialTeamList `008680E0` → layer 17 iop 0） | `{{u8 u32 u32}xv18}x~` | 前面的 `count`（`this+592`）：`for (j = 0; j < count; ++j) for (k = 0; k < v18; ++k)` → `xcount` |
| 同上 | `{u8 u32 count {…}xcount}x~#2` | `v18`（第一組之前讀的 u8，兩段迴圈共用）→ `xv18` |
| PopupPresent s40 0（`007B7CF0`）、PopupPresentMultiStatItem s40 10035（`00B09790`） | `{{u8 u32 u32}xvN}x~` | 前面的 `count`（`this+248`）→ `xcount` |
| PopupBuyMultiStatItem s40 10033（`00B03D00`） | `{{u8 u32 u32}xv18}x~` | 前面的 `count`（`this+592`）→ `xcount` |
| 同上 | 內層 `{…}x~`（界限 `this + 332*(v11-1) + 644`） | 同一圈開頭讀進該成員的 u32 → `xcount`；但成員每圈重讀，而迴圈內呼叫的 `sub_6C0180` 可能改寫它，所以保留 `x~` |
| PopupCreate s40 0（`0079BCA0`）與 Channel s43 6206（`00621840` → layer 30） | sub 2 / 3 / 6 的 `x~`、`x~#2`、`x~#3` | `v86`（payload offset 2 的 u32，在 switch 之前讀入；sub 1/4/5/7/8/9/10 已是 `xv86`）→ `xv86` |
| CreateChar_Special1 s43 8052（`00668E70`）、ItemShop s40 4（`006CC630`）、CreateChar_Special2 s40 0（`00671740`） | 只有 `notes`，沒有群組 | 迴圈主體不讀 payload（8052 的第二個迴圈只掃 client 清單；`006CC630` 第一圈就 return；`00671740` 掃 `this+452` 的陣列），不影響 layout |

`x?` 只剩 2 筆：ClubLobby s43 3004 與 UserListClub s40 0 的 sub-op 2（`bytes[15] {u32 u32 u8}x?`，只有當 15-byte 名字與本機項目相同才讀）。

---

## 9. 伺服器重寫建議（TypeScript 7.1 + Bun 1.4.5 + SQLite）

### 9.1 模組切分

| 模組 | 內容 | 狀態 |
|---|---|---|
| `codec.ts` | 幀編解碼、金鑰排程、交握輔助 | 已提供並逐指令驗證 |
| `layout.ts` | DSL parser / reader / writer | 已提供，`layout_test.ts` 全數通過 |
| `transport/frame-buffer.ts`、`send-queue.ts` | 有界 TCP 緩衝、完整幀組裝、部分送出 | 已實作於 `server/src/`，含測試 |
| `session.ts` | 連線狀態機、交握、keepalive、資源與時間限制 | 已實作於 `server/src/`；限制為初期政策，未經實機互通驗證 |
| `app.ts` | P2P 路徑與第二連線 9004 內的 5-byte 標頭（一般主連線不需要） | 待寫（選用） |
| `dispatch.ts` | C→S 依 session 狀態與 H2C 送點路由；S→C 另依目標 client layer 核對接收 layout | 待寫 |
| `storage/store.ts`、`ownership.ts`、`migrations.ts`、`sessions.ts` | DB 所有權、版本化 migration、連線紀錄與重啟復原 | 已實作；SQLite v2 另有帳號 hash 儲存，角色 schema 尚未建立 |

`.rev/ref` 的兩個模組只用到 Web 標準 API（`Uint8Array` / `DataView` / `TextEncoder`）與 `process.env`，
在 Node 22 `--experimental-strip-types` 下已實測通過；`server/` 另以 Bun 1.4.5 通過傳輸層測試。
TypeScript 7.1.x 目前 npm 查詢無此版本，正式型別驗收尚未完成；7.0.2 僅作補充診斷。
§9 為原始設計建議，實作與測試範圍以 `server/README.md` 為準。

### 9.2 連線狀態機（pseudo-code）

**僅示意，不可直接上線**：還缺緩衝總量上限、無效明文幀拒絕、逾時、例外清理、送出背壓及每連線序列化。
`codec.ts` 是演算法參考，沒有完整驗證截短幀、宣告長度、輸出大小；decode 的 tag 錯誤也會推進序號。
必須在呼叫前驗證完整幀，失敗後丟棄該連線與 coder，不能跳過錯誤繼續解碼。

```
onOpen(conn):
    conn.buf = ByteQueue()            // 取代 32 KiB ring
    conn.state = PLAIN
    conn.coder = null
    conn.lastKeepalive = now
    conn.lastFrameAt = now

onData(conn, chunk):
    conn.buf.push(chunk)
    while true:
        if conn.buf.length < 8: return
        total = conn.coder ? conn.coder.peekFromClient(conn.buf.head8())
                           : (buf[6] | buf[7] << 8) + 8
        if total < 8 || total > 0x8000: close(conn); return
        if conn.buf.length < total: return
        frame = conn.buf.take(total)
        if conn.state == PLAIN:
            {num, payload} = plain decode
            if num == 10 && payload.length == 0: // hello
                skey = random u32; ckey = random u32
                send(keyRequest(skey, ckey))      // 已是完整 opcode 11 明文幀，不可再包一次
                conn.coder = new Coder(skey, ckey)
                conn.state = WAIT_KEYREPLY
            continue
        {num, payload} = conn.coder.decodeFromClient(frame) // tag 不符即斷線；不可重試同一 coder
        if conn.state == WAIT_KEYREPLY:
            if num != 12 || payload.length != 0: close(conn); return
            conn.state = CODED
            continue
        if num == 20000:
            if payload.length != 0: close(conn); return
            conn.lastKeepalive = now
            continue
        handleApp(conn, num, payload)

handleApp(conn, num, payload):
    // 一般主連線沒有 5-byte 標頭；P2P／第二連線 9004 另走專用處理
    routeClientRequest(conn.sessionState, num, payload) // 依 H2C 送點建立請求白名單
    // c2h_opcodes / sub_5ECE70 是客戶端接收 S→C 的行為，不是伺服器接收 C→S 的路由
```

> **一般主連線 TCP payload 沒有額外的 5-byte 應用層標頭。** 原版 pump（`005E77E0`）以 `sub_C6E6A0(&num, &len, buf)` 取出幀後，直接把 `buf`（`len - 8` bytes）
> 交給 `sub_5ECE70(this, num, buf, len)` 與 `vt[43](this, num, buf, len)`；handler（如 `sub_70C350`）第一個讀的就是欄位
> （`v60 = *a2; Src = a2 + 1`）。送出時 `sub_C6E600(num, len, buf)` 同樣不經 composer。
> 5-byte 標頭（§3.1）用於 P2P plugin 的 composer / decomposer，以及第二條連線的 9004 幀內；不可外推為所有 TCP 路徑都沒有。
> `num == 20000`（keepalive）與 `num == 12`（key reply）是 `len == 0` 的幀。

### 9.3 SQLite schema 建議

```sql
CREATE TABLE layer (
  id   INTEGER PRIMARY KEY,
  cls  TEXT NOT NULL
);

CREATE TABLE opcode_layout (            -- .rev/c2h_opcodes.json
  cls     TEXT NOT NULL,
  slot    TEXT NOT NULL,                -- 's40' | 's43'
  op      TEXT NOT NULL,                -- 原樣保存 'default' 與 '-1'，不可合併
  kind    TEXT, handler TEXT, via TEXT,
  layout  TEXT NOT NULL,
  total   INTEGER,                      -- NULL = 變長 / 未定
  conf    TEXT, how TEXT,
  notes   TEXT,                         -- JSON array
  PRIMARY KEY (cls, slot, op)
);

CREATE TABLE handler_layout (           -- .rev/c2h_layouts.json
  handler TEXT PRIMARY KEY,
  layout  TEXT, ops TEXT, classes TEXT
);

CREATE TABLE forward (                  -- .rev/c2h_forward_resolved.json
  handler TEXT PRIMARY KEY,
  layer   INTEGER, cls TEXT, iop INTEGER,
  layout  TEXT, how TEXT
);

CREATE TABLE h2c_site (                 -- .rev/h2c_raw_walk2.json
  op     INTEGER NOT NULL,
  fn     TEXT NOT NULL,
  line   INTEGER NOT NULL,
  layout TEXT, total INTEGER, len TEXT,
  PRIMARY KEY (op, fn, line)
);

CREATE TABLE net_opcode (               -- .rev/net_opcodes.json
  op     INTEGER NOT NULL,
  cls    TEXT NOT NULL,
  method TEXT,
  PRIMARY KEY (op, cls)
);
```

4295 + 946 + 180 筆資料很小，啟動時可一次載入記憶體 Map，SQLite 留給查詢、人工覆寫與執行期 log。
此處是研究索引 schema 建議，不是帳號／角色的業務 schema。`op` 保留原始文字鍵：MyItemShop s40 同時有 `default` 與 `-1`。
若另建 `override` 表，應保留來源指紋、selector、各分支與修正原因；不可只覆寫單一 layout 字串而丟失互斥分支。
目前人工修正仍是獨立 JSON 參考，不會自動覆蓋表檔或註冊 Server handler。

### 9.4 測試策略

1. `codec_test.ts`：雙向 round-trip 與 peek 長度一致性（已有）。
2. `layout_test.ts`：DSL 與巢狀重建的 round-trip（已有，ALL OK）。
3. `layout_audit.ts`：全表 parse 稽核（已有）。
4. 新增：對每一筆有 layout 的 opcode，以 `writeLayout` 產生合成 payload 再 `readLayout`，
   檢查 `complete` 與 `warnings`；無法 round-trip 的 layout 進人工清單。
5. 實機驗證（必要）：以原版客戶端連上重寫伺服器，逐一核對
   tag 計數器初值、keyreq 未用欄位、keepalive 週期、32118 語意、以及 `x~` 標記的 layout（§8.1）。

---

## 10. 已知限制與未決問題

1. **無實機封包**：所有結論來自靜態分析；`codec.ts` 與 `coder_ref.py` 的一致性是「模型對模型」。
2. **`x~` 的界限要人工判讀**：v16 已把 `x?` 收斂成 `xvN` 或 `x~`（95 筆 layout、共 176 個群組標記改變：`?`→`~` 94、`?`→`xvN` 70、
   12 個是 `xv86` 同界限群組的 `#K` 重新編號），表裡只剩 2 筆 `x?`。`x~` 的判讀結果見 §8.1；
   其中 6039 / UserInfo s40 0 / Room 6158 的界限是 client 狀態，不在封包裡。
3. **%(n_multi_group)d 筆 layout 同層多個群組**（`layout_audit.ts` 的警告），需人工判讀是否巢狀。
4. **符號長度**：`bytes[v203]`（48 筆）等在 reader 中讀成「剩餘全部」。
5. **條件欄位** `[u32 if flag==1]`（GamePractice s40 36）reader 不支援。
6. **Union / 上限**：%(n_union)d 筆 `how = union`、%(n_med)d 筆 `conf = med` 的 layout 是互斥分支的聯集，長度為上限。
7. **空 layout 不等於沒有讀取**：空項目只代表提取器沒看到 payload 讀取；空項目的稽核尚未逐一人工確認。
8. **H2C**：44 個送點長度未知；多數 opcode 有多個送點與多份 layout。
9. **已修正（v17）**：舊的 `c2hcase._select` 在 case 內含 if/else/loop 時會把守衛條件洩漏進區塊（`0082DBC0`、`00618C30`）；
   v17 的流程式解析器不再產生這類註記（全表 0 筆）。`00618C30` op 4 與 `007B68A0` op 1/3 仍是空的（判斷為合理）。
10. **big handler 截斷**：`c2h.extract` 的 `maxlines` 已提高到 4000（僅 `006FE7A0`、`006D7CB0` 超過 1500 行，layout 不受影響）。
11. **欄位語意（v19）**：%(sem_unk)d 個欄位（%(sem_unk_pct).1f%%）仍是 `unknown`，%(sem_pass)d 個只知道「被傳給某個函式」；兩者都需要實機封包或更深的 callee 分析才能命名（§12.5）。
12. **欄位對應的缺口**（v19 盤點，詳見 §12.6）：%(sem_unmapped)d 個讀取事件沒有對到欄位、%(sem_guess)d 個欄位的位置是猜的、
    %(sem_litbad)d 個事件的文字位移與 layout 不一致；Result s40 1 / 2 需要「目的地運算式」規則，`||` 替代臂需要迭代索引。

---

## 11. 驗證紀錄

| 項目 | 方式 |
|---|---|
| Coder 常數與金鑰排程 | `rev.py dis C73070 0x400`、`C73420`、`C73480 0x220` 逐指令對照 |
| C→S 編碼 / S→C 解碼 | `sub_C78BA0`、`sub_C78740`、`sub_C78E90`、`sub_C78E50` 逐行對照 |
| 幀格式、控制幀 | `sub_C72AF0`、`sub_C72940`、`sub_C728F0` |
| 接收路徑 | `sub_C71FA0`、`sub_C78660`、`sub_C72330` |
| 交握 | `sub_C72710`、`CTCPClient::ProcessCoderPacket`、`sub_5C8D60` |
| 應用層標頭 | `sub_C6F480`、`sub_C6F4C0`、`sub_C6EF10` |
| 送出路徑 | `sub_A1A8D0`、`sub_808D30`、`sub_AEEFE0` / `AEEF20` / `AEEE60`、`sub_A57890`、`sub_A57A80`、`sub_B0BD80`、`sub_B0E060`、`sub_C6E8E0`、`sub_A01D10` |
| Tournament 分流 | `sub_5EB290`、`sub_5EB9C0`、`008A9510`、`008A9360`、`008C8540`、`sub_8CD470`、`sub_8CD750`、`008C2090`；vtable `0x10A52CC` / `0x10A6EEC` 的 slot 43/44/57/59/60 以 pefile 對照 |
| v16 loop 標記 | `c2h.py` 的 `_break_bound` / `_bound_note` / `_bound_unchanged` / `_retype_float_ints`；對 1432 個候選 handler 做 v15/v16 回歸比對，並人工核對 `00462620`、`008996E0`、`00624120`、`0064FDB0`、`005F0850`、`008C2230`、`005F25D0`、`00870320`、`006B5DB0`、`0079BCA0` |
| v17 提取器 | `c2hcase.py`（流程式 case 區塊）、`c2h.py`（qualified base call、copy 呼叫）、`c2h_merge2.py`（多目標轉送、相同 part 去重）；對 1580 個候選 handler + 全部 case 區塊（共 3987 個鍵）做 v16/v17 回歸比對：43 個鍵改變（23 個 handler、20 個 case），逐一讀過反編譯碼確認 |
| pump / pre-dispatcher | `005E77E0`、`sub_5ECE70` |
| 6038 builder | `sub_645E70` |
| 5002 | `sub_70C350` |
| 6070 鏈 | `00621AE0`、`0074B5C0`、`00469F10`、`006D7CB0`、`00AF7170` |
| TS ↔ Python codec | `codec_test.ts` 與 `coder_ref.py` 輸出逐 byte 相同 |
| DSL | `layout_test.ts`（ALL OK）、`layout_audit.ts` |
| 欄位語意（v18） | `c2h.py` 的 `READ_LOG` hook（3987 個 handler 開 / 關 hook 的 layout 0 差異）+ `sem.py`；人工核對 Room s43 8024、Lobby s43 7108 / 5002、PopupClub s40 1、ClubList s43 6446（`.rev/field_sem_notes.md`） |
| 欄位語意（v19） | `sem.py` 逐 part 對應、分組鍵修正、typed `count`、callee 標記、文字位移；`sem_struct_check.ts` 獨立重算並比對（§12.7）；`count` 角色 9 個 handler 逐一讀過（§12.6） |

%(sem_section)s
*本文件由 `.rev/make_doc.py` 產生；表檔更新後請重新執行。*
"""

doc = DOC % dict(
    n_ops=n_ops, n_layout=n_layout, n_classes=n_classes, n_handlers=n_handlers, n_default=n_default,
    n_cond=n_cond, n_alt=n_alt, n_ann=n_ann, n_sentinel=n_sentinel, how_dist=how_dist,
    s40_n=by_slot["s40"][0], s40_l=by_slot["s40"][1], s43_n=by_slot["s43"][0], s43_l=by_slot["s43"][1],
    conf=", ".join("%s %d" % (k, v) for k, v in sorted(n_conf.items(), key=lambda kv: -kv[1])),
    s40_min=s40_ops[0], s40_max=s40_ops[-1], s40_ops=len(s40_ops),
    s43_min=s43_ops[0], s43_max=s43_ops[-1], s43_ops=len(s43_ops),
    n_disp40=n_disp40, n_disp43=n_disp43, n_fwd=n_fwd, n_fwd_layout=n_fwd_layout,
    n_net=n_net, n_net_pairs=n_net_pairs, n_lay=n_lay, n_lay_l=n_lay_l, n_union=n_union, n_med=n_med,
    n_multi=n_multi, n_multi_group=n_multi_group, audit=audit,
    n_h2c_sites=n_h2c_sites, n_h2c_ops=n_h2c_ops, n_h2c_fields=n_h2c_fields, n_h2c_total=n_h2c_total,
    n_h2c_empty=n_h2c_empty, n_h2c_multi=n_h2c_multi,
    layer_table=layer_table, pre_table=pre_table, vt_table=vt_table,
    sem_section=sem_section, sem_unk=sem_roles.get("unknown", 0),
    sem_unk_pct=100.0 * sem_roles.get("unknown", 0) / max(sem_n, 1),
    sem_pass=sem_roles.get("value passed on", 0),
    sem_unmapped=sem_unmapped, sem_guess=sem_guess, sem_litbad=sem_litbad,
)

with open(OUT, "w", encoding="utf-8") as f:
    f.write(doc)
print("wrote", OUT, len(doc), "chars")
