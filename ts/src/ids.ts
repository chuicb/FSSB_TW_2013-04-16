/**
 * Packet id tables.  GENERATED - do not edit by hand.
 *
 * Regenerate with:  .venv/bin/python analysis/gen_ts_ids.py
 *
 * Every number here is pinned by the Python test suite (23 sections) and by
 * the disassembly checks in analysis/.  The dispatch structure matters:
 *
 *   layer 1  sub_5ECE70  base_common  38 ids   (inherited by every layer)
 *   layer 2  per layer, vtable slot 43 (+0xAC)
 *              lobby       sub_6F4690   96 ids   (48 jump table + 48 inline)
 *              room        sub_80D250  107 ids   (74 jump table + 33 inline)
 *              tournament  sub_8A9510   30 ids   (4 compares + 64-entry table)
 *   base     sub_5EB290  22 ids, of which 3 forward to interface 76
 *
 * The counter-intuitive part, and the thing most likely to be "fixed" wrongly
 * by someone reading the code: sub_5EB290 looks like it has 66 cases but only
 * 22 are real.  A `cmp` is only a case when a `je` follows it; the rest are
 * binary-search pivots.
 */


/** Layer 1: CInterfaceLayer::sub_5ECE70 (base-class common). */
export const BASE_COMMON_HANDLERS: ReadonlyMap<number, string> = new Map([
  [1004, 'sub_5F0CD0'],
  [1302, 'sub_5F5080'],
  [1501, 'sub_602840'],
  [1502, 'sub_602DA0'],
  [1503, 'sub_602ED0'],
  [3514, 'sub_5EDA10'],
  [3515, 'sub_602980'],
  [5032, 'sub_5F1FE0'],
  [5034, 'sub_5F6620'],
  [5046, 'sub_5F0990'],
  [5051, 'sub_5F0610'],
  [5202, 'sub_5F1330'],
  [5203, 'sub_5F4CC0'],
  [5205, 'sub_5F50A0'],
  [5314, 'sub_601480'],
  [5504, 'sub_5F5F60'],
  [5552, 'sub_5E7E20'],
  [5562, 'sub_5F15E0'],
  [6056, 'sub_5ECBA0'],
  [6077, 'sub_5F5110'],
  [6084, 'sub_5EE440'],
  [6110, 'sub_5F4120'],
  [6122, 'sub_5E9510'],
  [6300, 'sub_5FC870'],
  [6315, 'sub_5EEA30'],
  [6352, 'sub_5E9320'],
  [6381, 'sub_5F8090'],
  [6383, 'sub_5F8190'],
  [6751, 'sub_5FD5A0'],
  [6753, 'sub_5FD970'],
  [6757, 'sub_5FDB60'],
  [6758, 'sub_5EDC50'],
  [6760, 'sub_5EDFA0'],
  [6762, 'sub_5EE1E0'],
  [6877, 'sub_5EDC30'],
  [6901, 'sub_5FE6A0'],
  [8280, 'sub_5EE800'],
  [8302, 'sub_5EEF90'],
  [8304, 'sub_5EEFA0'],
  [8306, 'sub_5EF0F0'],
  [8309, 'sub_5FE0C0'],
  [8313, 'sub_5EDAC0'],
  [8322, 'sub_5EECB0'],
  [8352, 'sub_5EEF70'],
  [8497, 'sub_5EEEE0'],
  [8498, 'sub_5EEDF0'],
  [8500, 'sub_5EEC50'],
  [8551, 'sub_5EE900'],
  [8713, 'sub_5F0850'],
  [8719, 'sub_5F51B0'],
  [8725, 'sub_5EE440'],
  [8727, 'sub_5EE6F0'],
  [8805, 'sub_4562C0'],
  [9366, 'sub_5FBEB0'],
  [9445, 'sub_5FF820'],
  [9450, 'sub_602930'],
  [10023, 'sub_5F1830'],
  [10024, 'sub_5F1BF0'],
  [15005, 'sub_5F4290'],
  [15006, 'sub_5F4800'],
  [15010, 'sub_5F4970'],
]);

/** Layer 2, lobby: CInterfaceLayer_Lobby::sub_6F4690. */
export const LOBBY_HANDLERS: ReadonlyMap<number, string> = new Map([
  [1004, 'sub_707910'],
  [1501, 'sub_723EA0'],
  [3002, 'sub_709E00'],
  [3004, 'sub_5FFB60'],
  [3006, 'sub_707E00'],
  [3008, 'sub_7083E0'],
  [3012, 'sub_70CD10'],
  [3451, 'sub_709B10'],
  [3461, 'sub_709C90'],
  [3502, 'sub_722FD0'],
  [3506, 'sub_722EF0'],
  [3514, 'sub_70D480'],
  [4010, 'sub_B0CDE0'],
  [5002, 'sub_70C350'],
  [5042, 'sub_6F75C0'],
  [5317, 'sub_70D1A0'],
  [5319, 'sub_723040'],
  [5504, 'sub_5F5F60'],
  [5506, 'sub_722670'],
  [5508, 'sub_722530'],
  [5510, 'sub_7223F0'],
  [6011, 'sub_70D5E0'],
  [6017, 'sub_B0BE80'],
  [6039, 'sub_7188B0'],
  [6041, 'sub_6F74F0'],
  [6045, 'sub_70B630'],
  [6062, 'sub_70B860'],
  [6068, 'sub_718D10'],
  [6077, 'sub_71A0B0'],
  [6102, 'sub_70BE00'],
  [6152, 'sub_70B6E0'],
  [6168, 'sub_7209B0'],
  [6172, 'sub_71B940'],
  [6220, 'sub_6F7560'],
  [6301, 'sub_71D350'],
  [6302, 'sub_71E030'],
  [6306, 'sub_71D6D0'],
  [6308, 'sub_71E220'],
  [6311, 'sub_71DB70'],
  [6314, 'sub_71DBD0'],
  [6317, 'sub_71E280'],
  [6331, 'sub_71B070'],
  [6336, 'sub_71C020'],
  [6340, 'sub_71BAF0'],
  [6341, 'sub_71BFC0'],
  [6344, 'sub_71C480'],
  [6346, 'sub_71CDC0'],
  [6348, 'sub_71C250'],
  [6350, 'sub_71CB90'],
  [6354, 'sub_6F5F90'],
  [6412, 'sub_70C050'],
  [6712, 'sub_71DE10'],
  [6726, 'sub_71D510'],
  [6728, 'sub_71D730'],
  [6730, 'sub_71D790'],
  [6736, 'sub_70C1D0'],
  [6740, 'sub_720C40'],
  [6767, 'sub_725010'],
  [6773, 'sub_725140'],
  [6813, 'sub_6F5E40'],
  [6896, 'sub_B0E380'],
  [7077, 'sub_6F7270'],
  [7100, 'sub_725AF0'],
  [7101, 'sub_725D10'],
  [7108, 'sub_71A320'],
  [7201, 'sub_7112E0'],
  [7301, 'sub_B0D220'],
  [7420, 'sub_70CB90'],
  [7422, 'sub_70CC50'],
  [8002, 'sub_719430'],
  [8006, 'sub_708AE0'],
  [8020, 'sub_708170'],
  [8066, 'sub_709670'],
  [8070, 'sub_B0DE60'],
  [8081, 'sub_7075E0'],
  [8083, 'sub_707630'],
  [8212, 'sub_6F6790'],
  [8262, 'sub_6F6660'],
  [8280, 'sub_6F67F0'],
  [8437, 'sub_7230B0'],
  [8613, 'sub_721D10'],
  [8619, 'sub_721470'],
  [8801, 'sub_6F6450'],
  [9301, 'sub_5FCCF0'],
  [9303, 'sub_5FD2F0'],
  [10022, 'sub_721150'],
  [32100, 'sub_722AF0'],
  [40000, 'sub_AE7110'],
]);

/** Layer 2, room: CInterfaceLayer_Room::sub_80D250. */
export const ROOM_HANDLERS: ReadonlyMap<number, string> = new Map([
  [1501, 'sub_841350'],
  [3004, 'sub_5FFB60'],
  [3052, 'sub_80F640'],
  [3461, 'sub_83F3E0'],
  [3514, 'sub_840F60'],
  [4002, 'sub_81AE40'],
  [4006, 'sub_8306A0'],
  [4010, 'sub_812930'],
  [4014, 'sub_8239F0'],
  [5002, 'sub_819DD0'],
  [5061, 'sub_80F3E0'],
  [5202, 'sub_813C60'],
  [6017, 'sub_813C60'],
  [6021, 'sub_80E3B0'],
  [6025, 'sub_818590'],
  [6026, 'sub_80EEF0'],
  [6030, 'sub_816B00'],
  [6033, 'sub_819BF0'],
  [6039, 'sub_81B900'],
  [6041, 'sub_81BAC0'],
  [6047, 'sub_819600'],
  [6054, 'sub_836CC0'],
  [6055, 'sub_80EB90'],
  [6076, 'sub_817690'],
  [6084, 'sub_823BA0'],
  [6087, 'sub_823BA0'],
  [6090, 'sub_823C00'],
  [6122, 'sub_80EF80'],
  [6132, 'sub_83BDF0'],
  [6142, 'sub_81ADD0'],
  [6144, 'sub_83C210'],
  [6146, 'sub_83BC90'],
  [6172, 'sub_821FC0'],
  [6174, 'sub_83B980'],
  [6176, 'sub_83BB30'],
  [6186, 'sub_81AA60'],
  [6199, 'sub_842490'],
  [6306, 'sub_822FB0'],
  [6308, 'sub_823930'],
  [6311, 'sub_823470'],
  [6314, 'sub_8234D0'],
  [6317, 'sub_823990'],
  [6331, 'sub_822640'],
  [6336, 'sub_822D80'],
  [6340, 'sub_822160'],
  [6341, 'sub_823B40'],
  [6344, 'sub_839F30'],
  [6346, 'sub_83A6A0'],
  [6348, 'sub_839D00'],
  [6350, 'sub_83A470'],
  [6712, 'sub_823710'],
  [6728, 'sub_823010'],
  [6730, 'sub_823070'],
  [6763, 'sub_80E780'],
  [6803, 'sub_840E80'],
  [6807, 'sub_840EF0'],
  [6835, 'sub_8168C0'],
  [6896, 'sub_843240'],
  [7018, 'sub_817470'],
  [7025, 'sub_817990'],
  [7092, 'sub_81EAC0'],
  [7094, 'sub_81E9D0'],
  [7097, 'sub_83F3A0'],
  [7100, 'sub_843AA0'],
  [7101, 'sub_843900'],
  [7112, 'sub_779C80'],
  [7301, 'sub_835420'],
  [7304, 'sub_835F40'],
  [7420, 'sub_81AC50'],
  [7422, 'sub_81AD10'],
  [8004, 'sub_834150'],
  [8008, 'sub_81AE40'],
  [8010, 'sub_8350E0'],
  [8012, 'sub_836890'],
  [8014, 'sub_834A90'],
  [8017, 'sub_835400'],
  [8024, 'sub_8132F0'],
  [8028, 'sub_81ECC0'],
  [8050, 'sub_83CF10'],
  [8056, 'sub_80F530'],
  [8060, 'sub_80F490'],
  [8070, 'sub_818590'],
  [8072, 'sub_83CFA0'],
  [8073, 'sub_83E8D0'],
  [8075, 'sub_83E990'],
  [8077, 'sub_83EDE0'],
  [8079, 'sub_83F090'],
  [8280, 'sub_80EC60'],
  [8316, 'sub_80EA90'],
  [8408, 'sub_834E10'],
  [8496, 'sub_80F5C0'],
  [8601, 'sub_834B00'],
  [8610, 'sub_834F10'],
  [8701, 'sub_80F340'],
  [8703, 'sub_80F370'],
  [8711, 'sub_80F040'],
  [8751, 'sub_811D00'],
  [9301, 'sub_5FCCF0'],
  [9303, 'sub_5FD2F0'],
  [10022, 'sub_83BEF0'],
  [32100, 'sub_83D060'],
  [32102, 'sub_83D320'],
  [32106, 'sub_83D520'],
  [32108, 'sub_83DB10'],
  [32110, 'sub_83DC70'],
  [32112, 'sub_83E120'],
  [32114, 'sub_83E6C0'],
]);

/** Layer 3: CInterfaceLayer_Tournament::sub_8A9510. */
export const TOURNAMENT_HANDLERS: ReadonlyMap<number, string> = new Map([
  [5002, 'sub_8A9930'],
  [8066, 'sub_8ADB50'],
  [8362, 'sub_8AA110'],
  [8363, 'sub_8AA7E0'],
  [8367, 'sub_8AB4C0'],
  [8370, 'sub_8AAC70'],
  [8372, 'VT[57]'],
  [8375, 'sub_8AC440'],
  [8385, 'sub_8ABB80'],
  [8388, 'sub_8AAB50'],
  [8390, 'sub_8ABE40'],
  [8392, 'sub_8AC0C0'],
  [8394, 'sub_8AC5F0'],
  [8395, 'sub_8AD7C0'],
  [8397, 'sub_8AC2E0'],
  [8398, 'sub_8AD2A0'],
  [8399, 'sub_8AD490'],
  [8400, 'sub_8AC830'],
  [8401, 'sub_8ACDF0'],
  [8407, 'sub_8AE560'],
  [8410, 'sub_8AE250'],
  [8414, 'sub_8A9090'],
  [8416, 'sub_8A98D0'],
  [8417, 'sub_8A9040'],
  [8418, 'sub_8A9260'],
  [8421, 'sub_8B3380'],
  [8422, 'sub_8B45C0'],
  [8424, 'sub_8B4CF0'],
  [8426, 'sub_8B4A70'],
  [10022, 'sub_8B30A0'],
]);

/** Base records layer: CInterfaceLayer::sub_5EB290 (22 cases). */
export const BASE_HANDLERS: ReadonlyMap<number, string> = new Map([
  [1024, 'sub_5F5E00'],
  [1032, 'sub_5F5D50'],
  [1501, 'sub_602840'],
  [5504, 'sub_5F5F60'],
  [6057, 'sub_5EC5E0'],
  [6082, 'sub_5FC7E0'],
  [6171, 'call edx'],
  [6420, 'VT[44]'],
  [6421, 'VT[45]'],
  [6422, 'VT[47]'],
  [6423, 'VT[46]'],
  [6827, 'sub_600860'],
  [6828, 'sub_600670'],
  [6894, 'sub_602D60'],
  [8214, 'sub_5ECAA0'],
  [8760, 'sub_5EC920'],
  [9181, 'sub_5FC330'],
  [9185, 'sub_5FBF60'],
  [40003, 'call eax'],
]);

/** Of the 22, only these reach interface 76 via sub_5EB9C0. */
export const BASE_FORWARDED: ReadonlySet<number> = new Set([5002, 8066, 10022]);

/** Tournament ids the client sends.  None has a handler here. */
export const TOURNAMENT_REQUESTS: ReadonlySet<number> = new Set([8360, 8361, 8366, 8368, 8369, 8371, 8374, 8376, 8384, 8386, 8389, 8391, 8393, 8396, 8402, 8406, 8409, 8411, 8412, 8415, 8423, 8425]);

/** Tournaments ids the dispatcher sends to the do-nothing arm. */
export const TOURNAMENT_DROPPED: ReadonlySet<number> = new Set([8365]);

/** Union of layer-1 ids. */
export const BASE_COMMON_ALL: ReadonlySet<number> = new Set([1004, 1302, 1501, 1502, 1503, 3514, 3515, 5032, 5034, 5046, 5051, 5202, 5203, 5205, 5314, 5504, 5552, 5562, 6056, 6077, 6084, 6110, 6122, 6300, 6315, 6352, 6381, 6383, 6751, 6753, 6757, 6758, 6760, 6762, 6877, 6901, 8280, 8302, 8304, 8306, 8309, 8313, 8322, 8352, 8497, 8498, 8500, 8551, 8713, 8719, 8725, 8727, 8805, 9366, 9445, 9450, 10023, 10024, 15005, 15006, 15010]);

/** Every lobby id the dispatcher can route, named or not. */
export const LOBBY_ALL: ReadonlySet<number> = new Set([1004, 1501, 3002, 3004, 3006, 3008, 3012, 3451, 3461, 3502, 3506, 3514, 4010, 5002, 5042, 5202, 5317, 5319, 5504, 5506, 5508, 5510, 6011, 6017, 6030, 6039, 6041, 6045, 6062, 6068, 6077, 6084, 6102, 6152, 6168, 6172, 6220, 6301, 6302, 6306, 6308, 6311, 6314, 6317, 6331, 6336, 6340, 6341, 6344, 6346, 6348, 6350, 6354, 6412, 6420, 6421, 6712, 6726, 6728, 6730, 6736, 6740, 6767, 6773, 6813, 6835, 6896, 7077, 7100, 7101, 7108, 7112, 7201, 7301, 7420, 7422, 8002, 8006, 8020, 8066, 8070, 8081, 8083, 8212, 8262, 8280, 8281, 8437, 8613, 8619, 8801, 9301, 9303, 10022, 32100, 40000]);

/** Every room id the dispatcher can route. */
export const ROOM_ALL: ReadonlySet<number> = new Set([1501, 3004, 3052, 3461, 3514, 4002, 4006, 4010, 4014, 5002, 5061, 5202, 6017, 6021, 6025, 6026, 6030, 6033, 6039, 6041, 6047, 6054, 6055, 6076, 6084, 6087, 6090, 6122, 6132, 6142, 6144, 6146, 6172, 6174, 6176, 6186, 6199, 6306, 6308, 6311, 6314, 6317, 6331, 6336, 6340, 6341, 6344, 6346, 6348, 6350, 6712, 6728, 6730, 6763, 6803, 6807, 6835, 6896, 7018, 7025, 7092, 7094, 7097, 7100, 7101, 7112, 7301, 7304, 7420, 7422, 8004, 8008, 8010, 8012, 8014, 8017, 8024, 8028, 8050, 8056, 8060, 8070, 8072, 8073, 8075, 8077, 8079, 8280, 8316, 8408, 8496, 8601, 8610, 8701, 8703, 8711, 8751, 9301, 9303, 10022, 32100, 32102, 32106, 32108, 32110, 32112, 32114]);

/** Reached through the jump table but have no handler symbol. */
export const LOBBY_TABLE_ONLY: ReadonlySet<number> = new Set([6030, 6084, 6420, 6421, 6835]);

/** Reached through an inline `je`, no handler symbol. */
export const LOBBY_INLINE_ONLY: ReadonlySet<number> = new Set([5202, 7112, 8281]);
/** MySpecialTeam ids with a real handler (22 of 282 case labels). */
export const MY_SPECIAL_TEAM_IDS: ReadonlySet<number> = new Set([6172, 6306, 6308, 6311, 6314, 6317, 6331, 6340, 6341, 6420, 6710, 6712, 6714, 6716, 6718, 6720, 6722, 6724, 6728, 6730, 6738, 6742]);
/** Of those, not present in any table before round 5. */
/** MY_SPECIAL_TEAM_IDS: 9 ids newly discovered. */
export const MY_SPECIAL_TEAM_IDS_NEW: ReadonlySet<number> = new Set([6710, 6714, 6716, 6718, 6720, 6722, 6724, 6738, 6742]);

/** VSLobby ids that reach a handler (all 214; 96 were unknown before). */
export const VS_LOBBY_IDS: ReadonlySet<number> = new Set([5002, 5032, 5034, 5046, 5051, 5314, 5317, 5552, 5562, 6009, 6017, 6025, 6026, 6030, 6033, 6039, 6041, 6047, 6054, 6055, 6056, 6057, 6076, 6077, 6082, 6084, 6110, 6122, 6132, 6140, 6142, 6144, 6146, 6171, 6186, 6222, 6301, 6302, 6311, 6331, 6336, 6340, 6344, 6346, 6348, 6350, 6381, 6383, 6390, 6392, 6753, 6757, 6758, 6760, 6762, 6763, 6803, 6807, 6827, 6828, 7018, 7025, 7092, 7094, 7095, 7097, 7108, 7112, 7301, 7304, 7420, 7422, 8006, 8008, 8010, 8014, 8017, 8020, 8024, 8028, 8066, 8072, 8304, 8306, 8309, 8362, 8363, 8365, 8367, 8370, 8372, 8373, 8375, 8377, 8378, 8381, 8385, 8387, 8388, 8390, 8392, 8394, 8395, 8397, 8398, 8399, 8400, 8401, 8403, 8404, 8407, 8410, 8413, 8414, 8417, 8418, 8419, 8421, 8422, 8424, 8426, 8430, 8431, 8432, 8450, 8496, 8551, 8610, 8613, 8614, 8615, 8701, 8703, 8711, 8713, 8725, 8727, 8760, 9111, 9120, 9132, 9135, 9136, 9141, 9142, 9143, 9147, 9157, 9158, 9161, 9171, 9177, 9181, 9185, 9191, 9195, 9199, 9201, 9211, 9230, 9233, 9235, 9237, 9239, 9240, 9242, 9250, 9254, 9256, 9259, 9261, 9263, 9265, 9267, 9269, 9271, 9273, 9301, 9303, 9310, 9311, 9312, 9313, 9314, 9316, 9317, 9318, 9322, 9326, 9327, 9330, 9332, 9334, 9338, 9346, 9348, 9350, 9351, 9352, 9363, 9365, 9366, 15010, 15012, 15014, 15016, 15402, 32100, 32102, 32106, 32108, 32110, 32112, 32114]);
/** Of those, not present in any table before round 5. */
/** VS_LOBBY_IDS: 85 ids newly discovered. */
export const VS_LOBBY_IDS_NEW: ReadonlySet<number> = new Set([6009, 6140, 6222, 6390, 6392, 7095, 8365, 8373, 8377, 8378, 8381, 8387, 8403, 8404, 8413, 8419, 8430, 8431, 8432, 8450, 8614, 8615, 9111, 9120, 9132, 9135, 9136, 9141, 9142, 9143, 9147, 9157, 9158, 9161, 9171, 9177, 9191, 9195, 9199, 9201, 9211, 9230, 9233, 9235, 9237, 9239, 9240, 9242, 9250, 9254, 9256, 9259, 9261, 9263, 9265, 9267, 9269, 9271, 9273, 9310, 9311, 9312, 9313, 9314, 9316, 9317, 9318, 9322, 9326, 9327, 9330, 9332, 9334, 9338, 9346, 9348, 9350, 9351, 9352, 9363, 9365, 15012, 15014, 15016, 15402]);


/** Transport-level frame numbers, not packet ids. */
export const TCP_CONNECT = 10;
export const KEY_EXCHANGE = 11;
export const KEY_CONFIRM = 12;
export const CHANNEL_GAME = 32118;   // 0x7D76 - looks like a bad constant, is not

/** Interface numbers used by the client's vfn[44] switch. */
export const IFACE_LOBBY = 2;
export const IFACE_ROOM = 3;
export const IFACE_USERLIST = 28;
export const IFACE_TOURNAMENT = 76;
