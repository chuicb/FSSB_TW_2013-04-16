/**
 * Protocol constants — every value is pinned to recovered evidence
 * (tools/audit + docs/generated). Message IDs whose semantics are
 * established (legacy names + wire evidence) live in MSG; the numeric
 * constants come from the five old headers and the audited binary.
 */

/** GAMEKEY string constant ("A187FC0631150D53", >=13 occurrences in src). */
export const GAMEKEY = 'A187FC0631150D53';

/** TCP application frame: 8-byte header + body (usPacketNum at +4). */
export const FRAME_HEADER = 8;

/** Handshake control codes on the plain 8-byte frame (flows.md §7.1).
 * Frame: [0..3]=0, [4..5]=usPacketNum, [6..7]=body len, [8..]=body. */
export const CTRL = {
  /** client→server hello (sub_C72AF0). */
  HELLO: 10,
  /** server→client key material: 3B + <skey^MASK_SKEY><ckey^MASK_CKEY>
   * + 8B pad, len >= 16 (ProcessCoderPacket gate). */
  KEY_MATERIAL: 11,
  /** client→server ready — codec live afterwards. */
  READY: 12,
} as const;

/**
 * Established message IDs (name from the five headers; wire evidence in
 * docs/generated/packet-semantics.tsv). Server-relevant subset; extend
 * as handlers land.
 */
export const MSG = {
  // --- auth / session (NexusCommon.h) ---
  C2S_REQ_CHECK_VERSION: 1001, // iGameType(int), strVersion(char[MAX_VERSION_LENGTH])
  S2C_CHECK_VER: 1002, // ErrorCode(int)
  C2S_REQ_USERCERT: 1003, // strUserID, strUkey  (wire order: UserID→UKey, R54)
  S2C_USERCERT_RESULT: 1004, // ErrorCode(int), ...
  C2S_REQ_USERCERT2: 1023, // two ID/UKey pairs (dual-login form)
  S2C_USERCERT2_RESULT: 1024,

  // --- heartbeat (TW wire: 20000 family) ---
  HEARTBEAT: 20000,
  HEARTBEAT_REPLY: 20002,

  // --- lobby / channel (FSGameCommon.h names) ---
  C2S_REQ_CHOOSE_CHANNEL: 2001,
  S2C_CHOOSE_CHANNEL_RESULT: 2002,
  C2S_REQ_ROOMLIST: 3001,
  // R95 request pairing (send-site verbatim; N+1 reply convention):
  C2S_REQ_USER_RECORD: 6016, // sub_711D60: body [dw 0] -> reply 6017
  C2S_REQ_ROOM_USER_STATE: 6029, // sub_A2BCC0: body [dw Src], guard state{0,16} -> reply 6030
  C2S_REQ_CHANGE_TEAM: 6020, // sub_8120C0: body [dw newTeam] (1-current) -> 6017 op-2
  C2S_FLOW_SIGNAL_3003: 3003, // six-form control family (§8.21.2), C→S only
  C2S_READY_TOGGLE: 15301, // sub_812190: empty body -> R+704 toggle
  C2S_REQ_GAME_START: 6022, // sub_812240(1): [dw 0] (game flow red-line)
  C2S_REQ_PAUSE: 6046, // sub_812240(0): [dw 0] (game flow red-line)
  S2C_ROOM_INFO: 3002,
  S2C_ROOM_USER_STATE: 6030, // room-user-state entries (§8.18)
  S2C_ROOM_FLAG_6087: 6087, // [dw bool@0] 4B (§8.20, this+1640 flag)
  S2C_ROOM_FLAG_6090: 6090, // [dw bool@0] 4B (§8.20, this+1641 flag)
  S2C_ROOM_UI_REFRESH: 6122, // zero-wire UI refresh (§8.20, 3014 class)
  S2C_ROOM_PASS: 6054, // [17B password@0] room-password delivery (§8.23)
  S2C_ROOM_NAME_6132: 6132, // [15B name@0] (§8.23, player-match key)
  C2S_REQ_L_USERLIST: 3003,
  S2C_L_USER_INFO: 3004,
  C2S_REQ_CREATE_ROOM: 3005,
  S2C_CREATE_ROOM_RESULT: 3006, // dw kind;dw slot;dw ErrorCode (§8.7)
  C2S_REQ_JOIN_ROOM: 3007,
  S2C_JOIN_ROOM_RESULT: 3008, // dw mode;dw seat;dw flag;dw ErrorCode (§8.7)
  C2S_REQ_EXIT_CHANNEL: 3013, // doc-only reply (3014 not consumed, §8.10)
  S2C_EXIT_CHANNEL_RESULT: 3014,
  C2S_REQ_EXIT_ROOM: 4001,
  S2C_EXIT_ROOM_RESULT: 4002, // body helper-mediated (red line) — empty
  C2S_INVITE_USER: 4003, // 19B: [dw kind][15B target] (§8.11)
  S2C_INVITE_USER: 3012, // dual form (§8.10): form2=[dw][15B sender][dw roomID]
  C2S_CHAT: 5001, // [opt block]→strlen→strChat (R54 wire order)
  S2C_CHAT: 5002, // strSenderID→strlen→strChat (R54)
  // --- gameid rename flow (R105: PopupRename 8102→8103 / confirm 8104→8105) ---
  C2S_REQ_GAMEID: 8100, // empty body -> 8101 (kind0/1), build @L544484
  S2C_GAMEID_INFO: 8101, // [b kind]; kind1 [b sub][dw id@2][cp15 name@6][dw A@21][dw B@25]
  C2S_REQ_RENAME_GAMEID: 8102, // [dw id][cp15 name] (T_MSG_RENAME_*) -> 8103
  S2C_RENAME_GAMEID_RES: 8103, // [dw result] 1 ok / 0 taken / -1 charset-or-length
  C2S_REQ_CHANGE_GAMEID: 8104, // [dw id][cp15 name] (T_MSG_CHAR_*) -> 8105
  S2C_CHANGE_GAMEID_RES: 8105, // [b result] 1 ok / 0 fail

  C2S_CREATE_AVATAR_REQ: 8036, // 5 send-length variants (§8.12)
  S2C_CREATE_AVATAR_RES: 8037, // dw ErrorCode@0 first (1004-style)
  C2S_FS_AVATAR_DELETE_REQ: 8038, // 15B send
  C2S_STATE_8043: 8043, // three-shape state block (§8.22, key-dispatched)
  S2C_FS_AVATAR_DELETE_RES: 8039, // 3×dw (4×3 trace)
  S2C_AVATAR_SPECIAL_8054: 8054, // [dw][dw][12×dw]=56B (§8.15)
  RELIABLE_REPORT: 32118, // 18B frame, body 2,4,4 (tcp.md L44) — endpoint only

  // --- room / game state ---
  S2C_TEAM_MEMBER_RES: 6017, // RoomUserList (case-1: 15 named fields)
  S2C_INITIALGAME_REQ: 6030, // initial-game phase block
  S2C_GAMESTART_RES: 6025, // Process_StartGame [dw ErrorCode] (§8.18 R101)

  // --- reliable transport (321xx) ---
  RELIABLE_BEGIN: 32100, // S2C_REQUIRE_UDP_PACKET
  RELIABLE_DATA: 32101, // C2S_UDP_DATA
} as const;

/** Field size constants (NexusCommon.h; note _ID128 dual-define!). */
export const SIZES = {
  /** 14 (else-branch) or 128 (_ID128) — R53/R54 ambiguity. */
  LOGIN_ID: 14,
  LOGIN_ID_ID128: 128,
  /** 33 on the wire (szUKey[33] = MAX_USERKEY_LENGTH(32)+1, R54). */
  UKEY: 33,
  GAME_ID: 15, // szGameID[15] = 14+NUL
  PASSWORD: 8,
} as const;
