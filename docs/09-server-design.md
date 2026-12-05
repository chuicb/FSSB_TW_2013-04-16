# 09 — TypeScript / Bun / SQLite 伺服器設計對照

> 這章把前面 8 章的逆向結論**翻譯成可實作的架構**。
> 目標環境：**TypeScript 7.1 + Bun 1.4.5 + SQLite（`bun:sqlite`，內建）**。

---

## 1. 分層對照表

| 客戶端（C++） | 伺服器（TS/Bun） | 檔案 |
|---|---|---|
| `CTCPClient`（`sub_C71FA0` recv / `sub_C72330` framing / `sub_C72AF0` send） | `SocketSession`（`Bun.listen` 的 `socket.data`） | `src/net/session.ts` |
| `CTCPPacketCoder`（`sub_C73070` InitializeInstance / `sub_C78740` decrypt / `sub_C78BA0` encrypt） | `PacketCoder`（純函式、無狀態 I/O）**照 `tools/wire.py` 逐行移植** | `src/net/coder.ts` |
| `CPacketDecomposer` / `CPacketComposer`（5-byte 明文框架） | `Decoder` / `Encoder`（僅 TestMode 用） | `src/net/plain.ts` |
| `CInterfaceLayer::sub_5ECE70` | `InterfaceRouter`（大廳 opcode） | `src/net/router.ts` |
| `CLogicLayer_Game::sub_A25300` | `GameRouter`（球賽 opcode） | `src/game/router.ts` |
| `CLogicLayer_VSLobby::sub_A60CD0` | `LobbyRouter` | `src/lobby/router.ts` |
| `CInterfaceLayer_*`（50+ 個 UI 類別） | **不需要** —— 伺服器只看 opcode | — |
| `sub_C6E600(op, len, buf)` | `send(session, op, payload)` | `src/net/send.ts` |
| `sub_C6E650(32118, op, ret, err)` | `sendError(session, op, err)` | `src/net/send.ts` |

**關鍵洞見**：客戶端的 3 層分發（Interface / Logic / 場景）**在伺服器端應合併成 1 層**。
客戶端分層是為了 UI，伺服器只需要「opcode → handler」。

---

## 2. 連線與握手（照抄 `01-transport.md`）

> **先讀 `02-crypto.md` §4.2/§5.3/§7**：標頭排列、`len` 語意、`enable` 是兩個旗標
> 這三點舊版本都寫錯過。`tools/wire.py` 是唯一權威且已通過 0–39 byte 的 round-trip。

```ts
// src/net/session.ts
export class Session {
  seq = 0;                       // CTCPClient+0x8054+0x04
  enable = 0;                    // +0x08
  skey = 0; ckey = 0; K = 0;
  coder?: PacketCoder;
  recvBuf = new Uint8Array(0);   // 取代 0x8000 環形緩衝

  onData(chunk: Uint8Array) {
    // 1) 追加到 recvBuf（取代 sub_C71FA0 的 recv + avail += n）
    // 2) while (recvBuf.length >= 8) 嘗試解一個封包（見 §2.1）
  }
}
```

### 2.1 解包迴圈

```ts
// 取代 sub_C72330（framing）+ sub_C78660（探長）+ sub_C78740（decrypt）
function tryDecode(s: Session): Packet | null {
  if (s.recvBuf.length < 8) return null;
  if (!s.encrypted) {
    // 握手階段：明文 8-byte 標頭，op@[4..5]、len@[6..7]
    const len = u16le(s.recvBuf, 6);
    if (s.recvBuf.length < 8 + len) return null;
    return { op: u16le(s.recvBuf, 4), payload: s.recvBuf.subarray(8, 8 + len) };
  }
  // 加密階段：len@[7](lo)/[4](hi) ^ c2s_k16，seq 驗證
  return s.coder.parseC2S(s.recvBuf);   // ← tools/wire.py 的 server_parse_c2s
}
```

> **`tools/wire.py` 是加解密的權威實作**（asm 級，已通過 round-trip）。
> 移植成 TS 時**逐行照抄**，不要「重寫成漂亮的架構」。

### 2.2 握手狀態機（**已完全解出**，見 `02-crypto.md` §6）

```text
state 0  CONNECTED     send_enable=0  recv_enable=0
  ← op 10   明文 8B 標頭（全 0 + op@[4..5]）+ 0 payload     → 不必回
  ← op 11   明文 8B 標頭 + 16B payload
             payload[3..6]  ^ 0x453AB2F9 = skey   → coder+0x3C
             payload[7..10] ^ 0x177EEA12 = ckey   → coder+0x34
  → coder = new PacketCoder(skey, ckey);  兩個旗標設 1
  → op 12   明文 8B 標頭 + 0 payload
state 1  ENCRYPTED
  ← op 1003 / 1023（登入 / 帳號資訊，246 / 230 B）
  → op 1024（i32 result = 0）
state 2 … （見 docs/03、docs/10）
```

**為什麼握手是明文**：客戶端送出 op 11 時 `send_enable` 還是 0
（`sub_C733E0` 只在**收到** op 11 之後才被呼叫），所以 `sub_C78BA0` 直接 return，
`op@[4..5]`、`len@[6..7]` 不會被 XOR。接收端同理走 `recv_enable==0` 分支。

```ts
// src/net/handshake.ts
const K1 = 0x453AB2F9, K2 = 0x177EEA12;

export function readPlainHeader(buf: Uint8Array) {
  return { op: u16le(buf, 4), len: u16le(buf, 6) };   // recv_enable==0 分支
}

export function onKeyExchange(s: Session, payload: Uint8Array) {
  const skey = u32le(payload, 3) ^ K1;
  const ckey = u32le(payload, 7) ^ K2;
  s.coder = new PacketCoder(skey, ckey);   // 移植 tools/wire.py 的 Coder
  s.encrypted = true;
  sendPlain(s, 12, new Uint8Array(0));
}
```

> **不需要**雙模式偵測 —— 舊版擔心的「21 vs 24 bytes」問題已排除：
> 握手標頭與加密標頭**都是 8 bytes**。

## 3. 收發封包

```ts
// 取代 sub_C6E600 / sub_C6E700 / sub_C6E650
export function send(s: Session, op: number, payload: Uint8Array) {
  const wire = s.coder.buildS2C(op, payload);   // ← 等於 tools/wire.py 的 server_build_s2c
  s.socket.write(wire);
}

// op 32118 錯誤回報（sub_C6E650）
export function sendError(s: Session, failedOp: number, ret: number, wsa: number) {
  const p = new Uint8Array(10);
  const v = new DataView(p.buffer);
  v.setUint16(0, failedOp, true);
  v.setInt32(2, ret, true);
  v.setInt32(6, wsa, true);
  send(s, 32118, p);
}
```

### 3.1 壓縮座標（**最容易寫錯的地方**）

```ts
// 客戶端 sub_9A7F70 / sub_A424B0 的移植
export function packCoord(f: number): number {
  const b = new DataView(new ArrayBuffer(4)); b.setFloat32(0, f, false);
  const bits = b.getUint32(0, false);
  const e = ((bits & 0x7f800000) >>> 23) - 127;
  if (e + 7 < 0) return 0;
  return ((bits & 0x7fffff) >>> 12) | ((e + 7) << 11) | ((f < 0 ? 1 : 0) << 15);
}
export function unpackCoord(u: number): number {
  if (u === 0) return 0;
  const sign = (u >>> 15) & 1, exp = ((u & 0x7fff) >>> 11) - 7 + 127, man = u & 0x7ff;
  const bits = (sign << 31) | (exp << 23) | (man << 12);
  const b = new DataView(new ArrayBuffer(4)); b.setUint32(0, bits, false);
  return b.getFloat32(0, false);
}
```

> **伺服器必須準備兩套序列化器**：`u16 迷你浮點` 與 `f32 原始`。
> **客戶端不會回報模式**（`05` §2），所以第一版直接固定用 `f32`；
> 另備一個「座標超出 ±10000 就換路徑」的偵測器即可。
> 另注意：`1001/1013/1018/1021/1028` **永遠是 f32**，不受開關影響。

---

## 4. 資料模型（SQLite）

```sql
-- 帳號
CREATE TABLE account (
  id            INTEGER PRIMARY KEY,
  login_id      TEXT NOT NULL UNIQUE,      -- 41 bytes 帳號區（1003 前綴）
  pass_hash     TEXT NOT NULL,             -- 客戶端送的是「雜湊」不是密碼明文
  created_at    INTEGER NOT NULL,
  banned        INTEGER NOT NULL DEFAULT 0
);

-- 角色
CREATE TABLE character (
  id            INTEGER PRIMARY KEY,
  account_id    INTEGER NOT NULL REFERENCES account(id),
  slot          INTEGER NOT NULL,          -- 0..4（sub_5F5330 讀 +4056）
  name          TEXT NOT NULL,             -- 15 bytes（v13[70]）
  level         INTEGER NOT NULL,
  position      INTEGER NOT NULL,          -- TestCharData "Position"
  char_type     INTEGER NOT NULL,          -- "CharType"
  face_id       INTEGER NOT NULL,          -- "FaceID"
  height        INTEGER NOT NULL,          -- "Height"
  stats_json    TEXT NOT NULL DEFAULT '{}',
  UNIQUE(account_id, slot)
);

-- 背包（TestCharData "ItemList" 對應）
CREATE TABLE inventory (
  id            INTEGER PRIMARY KEY,
  character_id  INTEGER NOT NULL REFERENCES character(id),
  item_id       INTEGER NOT NULL,          -- <%d> in ItemList
  slot          INTEGER NOT NULL,
  equipped      INTEGER NOT NULL DEFAULT 0
);

-- 好友（opcode 6039 / 6331 / 6336 / 6344–6350）
CREATE TABLE friend (
  a_id INTEGER NOT NULL, b_id INTEGER NOT NULL,
  status INTEGER NOT NULL,                 -- 0=申請中 1=好友 2=黑名單
  PRIMARY KEY (a_id, b_id)
);

-- 俱樂部（8006…8028 / 40001）
CREATE TABLE club (
  id INTEGER PRIMARY KEY, name TEXT UNIQUE, master_id INTEGER NOT NULL,
  notice TEXT DEFAULT '', created_at INTEGER NOT NULL
);
CREATE TABLE club_member (
  club_id INTEGER NOT NULL, character_id INTEGER NOT NULL,
  rank INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (club_id, character_id)
);

-- 任務（15008–15021）
CREATE TABLE quest_progress (
  character_id INTEGER NOT NULL, quest_id INTEGER NOT NULL,
  progress INTEGER NOT NULL DEFAULT 0, done INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (character_id, quest_id)
);

-- 賽季（9101 的 seasonId）
CREATE TABLE season ( id INTEGER PRIMARY KEY, name TEXT, starts_at INTEGER, ends_at INTEGER );
```

**效能要點**：
* 全部用 `PRAGMA journal_mode = WAL;`
* 熱路徑（角色位置）**不要**寫 DB —— 放記憶體 `Map<charID, Character>`；
  只在「下線 / 換場景 / 每 30 秒」批量 flush。
* 球賽狀態（`06-game-sync.md` 的 1000–1047）**完全在記憶體**，比賽結束才落 DB。

---

## 5. 路由表（單一 Map，合併 3 層）

```ts
type Handler = (s: Session, p: Uint8Array) => void | Promise<void>;

// 大廳（來自 sub_A60CD0 的 129 個轉發 + sub_5ECE70）
const lobby = new Map<number, Handler>([
  [11,    onKey],           // C2S_KEY
  [1003,  onLogin1003],
  [1023,  onLogin1023],
  [5001,  onChat],
  [6006,  onSelectServer],
  [6038,  onCharSelect],    // 27 個發送點，最常見
  [6061,  onShopList],
  [6069,  onChannelList],
  [6078,  onInterLayerQuery],
  [6151,  onClubList],
  [6704,  onPgGameReady],
  ...
]);

// 球賽（來自 sub_A25300）
const game = new Map<number, Handler>([
  [1000,  onCharacterMove],   // C2S only
  [1001,  onMoveEnd],
  [1003,  onAction],
  ...
  [20005, onPing],
]);

function dispatch(s: Session, op: number, p: Uint8Array) {
  const h = s.state === 'IN_GAME' ? (game.get(op) ?? lobby.get(op))
                                  : lobby.get(op);
  if (!h) { s.metrics.unknownOp(op); return; }   // 客戶端 default 也是丟棄
  h(s, p);
}
```

> **不要**照抄客戶端的「三層轉發」。但**要保留**「未知 opcode 直接丟棄」的行為。

---

## 6. 實作順序（建議）

| 階段 | 內容 | 驗收 |
|---|---|---|
| 1 | `PacketCoder`（移植 `tools/wire.py`）+ 單元測試 | payload 0–39 round-trip |
| 2 | `Session` + 握手（op 10/11/12） | 客戶端能連上並停在登入畫面 |
| 3 | op 1003/1023 帳號、op 1024 回應 | 客戶端能進選角 |
| 4 | 選角 / 選頻道（6006/6038/6069/**6082**）；6082 送 **0 B**，客戶端自己去連 | 能進大廳 |
| 5 | 大廳玩家列表 + 移動（9111 / 91xx） | 看得到人、會動 |
| 6 | 開房間 + 開始比賽（6702–6705 / 6076 / 1101） | 能進球場 |
| 7 | 球賽同步（1000–1047 + 20005） | 能跑能投 |
| 8 | 聊天 / 好友 / 俱樂部 / 商店 | 週邊功能 |

**階段 1–2 可以在 `02-crypto.md` 與 `01-transport.md` 的規格下**現在**就開工**
（這兩章的證據等級是 [A]，且有可執行模型）。

---

## 7. 已知風險

| 風險 | 影響 | 緩解 |
|---|---|---|
| ~~Q1 握手 framing~~ | **已完全解出**（§2.2） | 無需 fallback |
| ~~Q5 壓縮模式告知~~ | **已解**（客戶端不告知；預設 f32，見 `05` §2） | 備兩條路徑 |
| S2C 大廳欄位大量未還原 | 大廳功能不完整 | 抓包 + `tools/s2c_survey.py` 反推 |
| 客戶端有反作弊（15021 / HackShield 6381–6392） | 被踢 | 正確回 `[cheat] Quest Cheat OK` |
| `dword_11B6xxx` 247 個旗標未知 | 行為差異 | 全部視為客戶端本機設定 |
