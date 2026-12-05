# -*- coding: utf-8 -*-
"""Master packet table.

Two independent facts must be merged:
  A) what the client SENDS
     - 139 composers  (id + ordered payload fields)
     - 944 raw  sub_C6E650(32118, <id>, a, b)  calls -> payload is LITERALLY 8 bytes:
         dword a (LE) + dword b (LE)   (see sub_C72940 / sub_C6E650)
  B) what the client RECEIVES
     - 7 switch-table dispatchers, each case -> handler function

Output: analysis/packet_db.json
"""
import re, json

SRC = 'FreeStyleU_DEVM.exe.c'
src  = open(SRC, encoding='utf-8', errors='replace').read()
lines = src.split('\n')
starts = []
for i, ln in enumerate(lines):
    m = re.match(r'^//----- \(([0-9A-F]{8})\) ', ln)
    if m: starts.append((int(m.group(1), 16), i))
starts.sort()
addr2i = {a: i for i, (a, _) in enumerate(starts)}
sline  = [s[1] for s in starts]

def body(addr):
    i = addr2i[addr]
    end = starts[i+1][1] if i+1 < len(starts) else len(lines)
    return '\n'.join(lines[starts[i][1]:end])

def func_at_line(ln):
    import bisect
    i = bisect.bisect_right(sline, ln) - 1
    return starts[i][0] if i >= 0 else 0

# ---------------------------------------------------------------- A1: composers
sc = json.load(open('analysis/composer_schemas.json'))
send = {}
for s in sc:
    if s['is_reader']:        # these are receive-side helpers, not senders
        continue
    send.setdefault(s['id'], []).append(dict(
        kind='composer', addr=s['addr'], sig=s['sig'][:130], variant=s['variant'],
        nfields=s['nfields'], size=s['fixed_size'],
        fields=[[f['t'], f['expr']] for f in s['fields']]))

# ---------------------------------------------------------------- A2: raw sends
#   sub_C6E600(a1 = PACKET ID, a2 = length, a3 = data pointer)
#     -> sub_C72AF0(client, id, len, data)  -> fills [4]=id [6]=len, memcpy payload, Encode
#   So the payload is EXACTLY what the caller built at `data`, length `a2`.
#
#   sub_C6E650(a1 = PACKET ID, a2 = FIELD16, a3 = DWORD_A, a4 = DWORD_B)
#     -> sub_C72940(client, id, F16, A, B) -> 18-byte coder-level frame:
#          [4..5]=id [6..7]=10(const) [8..9]=F16 [10..13]=A [14..17]=B
#     i.e. payload = u16 F16, u32 A, u32 B  (10 bytes)
#
#   IMPORTANT: every single sub_C6E650(...) call in this binary is guarded by
#   `if (vX != 0)` where vX was optimised away to 0 by the compiler, so those
#   949 call sites are DEAD CODE.  sub_C6E600 is the real send API.
raw = {}
for m in re.finditer(r'\bsub_C6E600\(\s*(\d+)\s*,\s*([^,]+),\s*([^;{}]*)\)', src):
    pid, ln, ptr = int(m.group(1)), m.group(2).strip(), m.group(3).strip()
    line = src.count('\n', 0, m.start())
    raw.setdefault(pid, []).append(dict(kind='blob', caller='%08X' % func_at_line(line),
                                       length_expr=ln[:60], buf=ptr[:60]))
# the (mostly dead) 18-byte fixed-shape API, recorded for completeness
fixed = {}
for m in re.finditer(r'\bsub_C6E650\(\s*(\d+)\s*,\s*(\d+)\s*,([^;{}]*)\)', src):
    pid, f16 = int(m.group(1)), int(m.group(2))
    line = src.count('\n', 0, m.start())
    fixed.setdefault(pid, []).append(dict(caller='%08X' % func_at_line(line), field16=f16))

# ---------------------------------------------------------------- B: receivers
DISPATCHERS = {
    'TCP.Game':           (0xA25300, 'CLogicLayer_Game::OnReceivePacket'),
    'TCP.GamePlayGround': (0x979E30, 'CLogicLayer_GamePlayGround::OnReceivePacket'),
    'TCP.Lobby':          (0x6F1310, 'CInterfaceLayer_Lobby::OnReceivePacket'),
    'TCP.Room':           (0x82DBC0, 'CInterfaceLayer_Room::OnReceivePacket'),
    'TCP.ItemShop':       (0x6C9C10, 'CInterfaceLayer_ItemShop::OnReceivePacket'),
    'TCP.VSLobby':        (0xA91D30, 'CInterfaceLayer_VSLobby::OnReceivePacket'),
    'P2P.Host':           (0xA4BE60, 'IFSP2PNetEventHandler::OnReceive'),
}
recv = {}
for tag, (addr, desc) in DISPATCHERS.items():
    b = body(addr)
    for m in re.finditer(r'\bcase (0x[0-9A-Fa-f]+|\d+)u?:', b):
        v = int(m.group(1), 16) if m.group(1).lower().startswith('0x') else int(m.group(1))
        tail = b[m.end():m.end()+500]
        # the first thing the case does
        tgt = re.search(r'(sub_[A-F0-9]{6})\s*\(', tail)
        vs  = re.search(r'\+\s*(\d+)\s*\)\)\(\s*this', tail)
        if tgt:   handler = tgt.group(1)
        elif vs:  handler = 'vslot+%s' % vs.group(1)
        else:     handler = 'inline'
        lst = recv.setdefault(v, [])
        if not any(x['disp'] == tag for x in lst):
            lst.append(dict(disp=tag, desc=desc, handler=handler))

# ---------------------------------------------------------------- merge
allids = sorted(set(recv) | set(send) | set(raw) | set(fixed))
db = []
for pid in allids:
    s, r, w, f = send.get(pid, []), recv.get(pid, []), raw.get(pid, []), fixed.get(pid, [])
    dirs = []
    if s or w: dirs.append('C->S')
    if r:      dirs.append('S->C')
    db.append(dict(
        id=pid,
        direction='/'.join(dirs) or '?',
        c2s_composers=s,                      # 5-byte header, typed fields
        c2s_blob=w[:6], n_blob_sends=len(w),  # 5-byte header + opaque payload
        c2s_fixed10=f[:4],                    # 18-byte coder frame (dead code)
        s2c_receivers=r,
        tx_size=(s[0]['size'] if s else None),
        payload_model=('composer-fields' if s else
                       ('opaque-blob' if w else
                        ('u16+u32+u32 (dead)' if f else None))),
    ))
json.dump(db, open('analysis/packet_db.json', 'w'), indent=1)

print('packet ids in db      :', len(db))
print('  C->S only           :', sum(1 for p in db if p['direction'] == 'C->S'))
print('  S->C only           :', sum(1 for p in db if p['direction'] == 'S->C'))
print('  both                :', sum(1 for p in db if p['direction'] == 'C->S/S->C'))
print('  with composer       :', sum(1 for p in db if p['c2s_composers']))
print('  with opaque blob    :', sum(1 for p in db if p['c2s_blob']))
print('  with TCP receiver   :', sum(1 for p in db if any(x['disp'].startswith('TCP') for x in p['s2c_receivers'])))
print('  with P2P receiver   :', sum(1 for p in db if any(x['disp']=='P2P.Host' for x in p['s2c_receivers'])))
print('  NO receiver info    :', sum(1 for p in db if not p['s2c_receivers']))
