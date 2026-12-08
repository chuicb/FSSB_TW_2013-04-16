#!/usr/bin/env python3
"""Decode the clientoption.opt loader (sub_5C8FB0 @ 0x005C8FB0).

The listing renders this function as an empty stub; the binary is a
GetPrivateProfileIntA loop that re-reads ~119 option slots from
`.\\clientoption.opt` `[CLIENTOPTION]` at startup. For every
`call dword ptr [0x106D16C]` (the IAT entry for GetPrivateProfileIntA),
traces back the pushed lpKeyName pointer and the pushed nDefault, and maps
them to the slot the following `mov [0x011B67F0+4*n], eax` store writes.

Prints the full slot -> key map observed in the loader.
"""
import os, re, sys, struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

EXE = 'FreeStyleU_DEVM.exe'
BASE = 0x00400000
RAWOFF = 0x1000
TSIZE = 0x00C6C000
LOADER = 0x005C8FB0
LOADER_END = 0x005CA100   # runs past the listing stub; scanner bound
IAT = 0x0106D16C          # GetPrivateProfileIntA
SINGLETON = 0x011B67F0
LO, HI = LOADER, LOADER_END

EXPECTED = {
    0: 'm_Client_pak_use',
    1: 'm_bIsTestOptionEabled',
    2: 'm_bIsAdvertisementEnabled',
    4: 'm_bIsEchoPacketEnabled',
    5: 'm_b3SecViolation',
    9: 'm_Airball',
    10: 'm_Bandwidthcheck',
    11: 'm_Bannermode',
    12: 'm_Basicskillslotextension',
    13: 'm_Belittlenormalchat',
    14: 'm_Blockeddunklocusmod',
    15: 'm_Blockedshootlocusmod',
    16: 'm_Clubbutton',
    17: 'm_Decreasenicepassprob',
    18: 'm_Dreamaifile',
    19: 'm_Driveinteamcheck',
    20: 'm_Extendroompositionset',
    21: 'm_Hsserverinterlock',
    22: 'm_Hsupdateex',
    23: 'm_Hsconfignouse',
    24: 'm_Ingameadvantage',
    25: 'm_Instanttournament',
    26: 'm_Interceptloseballevent',
    27: 'm_Intro',
    28: 'm_Korlogic',
    29: 'm_Koreafatigue',
    30: 'm_Levelemblem',
    31: 'm_Matchmaking',
    32: 'm_Maxshootprob',
    33: 'm_Newusersupport',
    34: 'm_Reverseepisode',
    35: 'm_Observer',
    36: 'm_Quickjoin',
    37: 'm_Shout',
    38: 'm_Specialcharleveldivision',
    39: 'm_Specialsoundoff',
    40: 'm_Useresultex',
    41: 'm_Veil',
    42: 'm_Windowfullmodequickchange',
    43: 'm_Wintertest',
    44: 'm_Wondergirls',
    45: 'm_Runandgun',
    46: 'm_Sosimblock',
    47: 'm_Banneduserchat',
    48: 'm_Billingerror',
    49: 'm_Cashbuttonoff',
    50: 'm_Channellistpage',
    51: 'm_Characterlock',
    52: 'm_Chatclipboard',
    53: 'm_Chinabalance',
    54: 'm_Chinafatigue',
    55: 'm_Chinalogic',
    56: 'm_Chinarookie',
    57: 'm_Chinashout',
    58: 'm_Chinabugfixlogic',
    59: 'm_Chnppladidas',
    60: 'm_Clubleagueresult',
    61: 'm_Createcharlevel',
    62: 'm_Edittextbox',
    63: 'm_Gmfunction',
    64: 'm_Hackshielduserutil',
    65: 'm_Hidecash',
    66: 'm_Hidepbuttonincharinfo',
    67: 'm_Itemlock',
    68: 'm_Pauseitem',
    69: 'm_Privateroomview',
    70: 'm_Publisher',
    71: 'm_Readybutton',
    72: 'm_Specialteam',
    73: 'm_Statnum12',
    74: 'm_Versioncheck',
    75: 'm_3pointshootprob',
    76: 'm_Collisionslowcheck',
    77: 'm_Courticoninvisible',
    78: 'm_Lagpivotend',
    79: 'm_Macrochatforcash',
    80: 'm_Taiwanbalance',
    81: 'm_Taiwandivanim',
    82: 'm_Cashchargeweblink',
    83: 'm_Defaultwindowmode',
    84: 'm_Gacha',
    85: 'm_Removeclubtatoopoint',
    86: 'm_Weblogin',
    87: 'm_Extendplaybgm',
    88: 'm_Fullcourtchange',
    89: 'm_Skillslot10addbugbix',
    90: 'm_Thailoading',
    91: 'm_Thairesultppl',
    92: 'm_Clubbuttonoff',
    93: 'm_Clubresourceoff',
    94: 'm_Eportscardoff',
    95: 'm_Udpsizepacking',
    96: 'm_Onemanteam',
    97: 'm_SequentPopup',
    98: 'm_EmoticonDefaultOn',
    99: 'm_AlphabetUse',
    100: 'm_ChinaBackground',
    101: 'm_ChinaMDHackProtect',
    102: 'm_StealCompetitionLoseBallEvent',
    103: 'm_LowJumpRebound',
    104: 'm_Interceptloseballevent2',
    105: 'm_TwoStepModify',
    106: 'm_TurnAroundFadeAwayModify',
    107: 'm_DoubleClutch2Modify',
    108: 'm_TipInModify',
    109: 'm_PowerForwardBalance',
    110: 'm_Replay',
    111: 'm_KBLCharacter',
    112: 'm_LogicTestMode',
    113: 'm_FullObserver',
    114: 'm_NewBMVIP',
    115: 'm_RankingResetItem',
    117: 'm_ShoutLengthLimitBugFix',
    118: 'm_JapanIdolTeam',
    121: 'm_GamemodeUnion',
    124: 'm_CrashReport_use',
    125: 'm_release_complex_operation',
    126: 'm_hackShield_off',
    132: 'm_DivideAnimation',
}


def sec_map():
    d = open(EXE, 'rb').read()
    pe = struct.unpack_from('<H', d, 0x3C)[0]
    nsec = struct.unpack_from('<H', d, pe + 6)[0]
    size_opt = struct.unpack_from('<H', d, pe + 20)[0]
    secs = []
    o = pe + 24 + size_opt
    for i in range(nsec):
        name = d[o:o + 8].rstrip(b'\0').decode('ascii', 'replace')
        vsize, va, rawsize, rawoff = struct.unpack_from('<IIII', d, o + 8)
        secs.append((name, va, vsize, rawoff, rawsize))
        o += 40
    return d, secs

def va2off(va, secs):
    rva = va - 0x400000
    for name, sva, vsize, rawoff, rawsize in secs:
        if sva <= rva < sva + vsize:
            return rawoff + (rva - sva)
    return None

def cstr(d, off):
    end = d.index(b'\0', off)
    return d[off:end].decode('ascii', 'replace')

def main():
    d, secs = sec_map()
    code = d[RAWOFF:RAWOFF + TSIZE]
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.skipdata = True
    s = LOADER - 0x401000
    e = min(LOADER_END - 0x401000, TSIZE)
    ins_list = [i for i in md.disasm(code[s:e], LOADER)]

    # walk instructions; track pushed pointers to .rdata (lpKeyName) and the
    # slot written by the next absolute store after the call.
    slots = {}
    pending_key = None
    for idx, ins in enumerate(ins_list):
        if ins.mnemonic != 'call':
            continue
        if 'dword ptr [0x%x]' % IAT not in ins.op_str.lower():
            continue
        # walk the preceding pushes: the last push before the call is the
        # lpSectionName (0x10865b4 "CLIENTOPTION"); the one before it is the
        # lpKeyName.
        ptrs = []
        for ins2 in reversed(ins_list[:idx]):
            if ins2.mnemonic == 'push':
                m = re.match(r'^0x([0-9a-fA-F]+)$', ins2.op_str.strip())
                if m:
                    v = int(m.group(1), 16)
                    if 0x0106D000 <= v < 0x01181000:   # .rdata range (VA)
                        ptrs.append(v)
            if len(ptrs) >= 2:
                break
        if len(ptrs) < 2:
            print('WARN: GetPrivateProfileIntA at 0x%08X without key+section push'
                  % ins.address)
            continue
        app, key = ptrs[0], ptrs[1]
        off = va2off(key, secs)
        keyname = cstr(d, off) if off else '?'
        # find the following absolute store to the singleton
        for ins2 in ins_list[idx + 1: idx + 30]:
            mm = re.search(r'\[0x([0-9a-f]{7,8})\]', ins2.op_str.lower())
            if mm:
                dst = int(mm.group(1), 16)
                if SINGLETON <= dst < SINGLETON + 4 * 208:
                    slot = (dst - SINGLETON) // 4
                    slots.setdefault(slot, []).append(
                        (keyname, ins.address, ins2.address))
                    break

    HERE = os.path.dirname(os.path.abspath(__file__))
    ok = True
    def bad(msg):
        nonlocal ok
        ok = False
        print('FAIL:', msg)

    # pin the section name and the file name (both read by lpSectionName /
    # lpFileName pushes at every site)
    section_at = va2off(0x010865B4, secs)
    file_at = va2off(0x010865DC, secs)
    section = cstr(d, section_at) if section_at else '?'
    fname = cstr(d, file_at) if file_at else '?'
    print('section string: %r   file string: %r' % (section, fname))
    if section != 'CLIENTOPTION':
        bad('lpSectionName string mismatch: %r' % section)
    if fname != '.\\clientoption.opt':
        bad('lpFileName string mismatch: %r' % fname)

    actual = {slot: key for slot, lst in
              ((s, v[0][0]) for s, v in slots.items() for v in [v])}
    # collapse (each slot written once in this build)
    actual = {}
    for slot, lst in slots.items():
        actual.setdefault(slot, []).extend(k for k, _, _ in lst)
    flat = {slot: v[0] for slot, v in actual.items() if len(v) == 1}
    dup = {slot: v for slot, v in actual.items() if len(v) != 1}
    if dup:
        bad('slots written more than once by the loader: %s'
            % {s: v for s, v in dup.items()})
    print('GetPrivateProfileIntA sites decoded: %d' % sum(len(v) for v in slots.values()))
    print('slots written by the loader     : %d' % len(flat))
    for slot in sorted(flat):
        print('  slot %-4d key=%r' % (slot, flat[slot]))
    if len(flat) != len(EXPECTED):
        missing = sorted(set(EXPECTED) - set(flat))
        extra = sorted(set(flat) - set(EXPECTED))
        bad('loader map size mismatch: expected %d slots, found %d (missing %s, extra %s)'
            % (len(EXPECTED), len(flat), missing, extra))
    else:
        wrong = [(s, flat[s], EXPECTED[s]) for s in EXPECTED if flat.get(s) != EXPECTED[s]]
        for s, got, exp in wrong:
            bad('slot %d: expected key %r, found %r' % (s, exp, got))
    if 158 in flat:
        bad('slot 158 (opt_idx_158) IS rewritten by the loader -- the'
            ' constructor-set-immutable claim for the float32 gate would be void')
    if not ok:
        return 1
    print('loader writes exactly the documented 119 slots, slot 158 untouched')
    return 0

if __name__ == '__main__':
    sys.exit(main())
