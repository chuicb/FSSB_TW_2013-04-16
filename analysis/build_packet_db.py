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
#
# ★ CORRECTED.  The two send APIs do NOT take a packet id as their first
#   argument.  Pinned by running the real functions under unicorn
#   (analysis/verify_send_api.py):
#
#   int __cdecl sub_C6E600(__int16 a1, unsigned __int16 a2, void *a3)
#     -> sub_C72AF0(client, Src=a1, len=a2, data=a3)
#     -> frame[4..5]=a1  frame[6..7]=a2  frame[8..]=a3 bytes
#        a1 IS the packet id for game traffic (946 call sites, 410 distinct
#        values, all in real id ranges; the busiest are 6069/6038/6330/6343).
#        a2 is a byte COUNT.  a3 is the caller-built 5-byte game header plus
#        payload, copied verbatim.
#
#        ★ One exception, and it is a dead-code artefact: sub_44AD60 calls
#          sub_C6E600(5318, 0, buf) with length 0 and then guards on a local
#          the compiler proved is 0.  5318 looks like an id because it is in
#          that range, but nothing is ever sent from here.  It is the only
#          such site and it is recorded as 'dead-caller' below rather than
#          silently dropped.
#
#   int __cdecl sub_C6E650(__int16 a1, __int16 a2, int a3, int a4)
#     -> sub_C72940(client, Src=a1, a3=a2, a4=a3, a5=a4)
#     -> a fixed 18-byte coder frame:
#          [4..5]=a1  [6..7]=10 (a hardcoded LENGTH, not an id)
#          [8..9]=a2  [10..13]=a3  [14..17]=a4
#        So a2 is a 16-bit FIELD VALUE.  This API cannot express a packet id
#        at all: the game header is never built here.
#
#   ★ Every one of the 949 sub_C6E650 call sites is guarded by `if (vX != 0)`
#     where the compiler proved vX==0, so they are all DEAD CODE.
#     sub_C6E600 is the only live send API.
#
#   ★ The earlier version of this file harvested sub_C6E650's FIRST argument
#     (always 32118) instead of its second, and treated that as the id set.
#     That is where the bogus "594 ids, 590 unreachable" came from.  It also
#     silently dropped all 946 sub_C6E600 sites because the regex only looked
#     at C6E650.  Both are fixed below.
# The first argument is the packet id.  5318 with length 0 is the single
# dead caller described above; it is kept but flagged.
raw = {}
for m in re.finditer(r'\bsub_C6E600\(\s*(\d+)\s*,\s*([^,]+),\s*([^;{}]*)\)', src):
    pid, ln, ptr = int(m.group(1)), m.group(2).strip(), m.group(3).strip()
    line = src.count('\n', 0, m.start())
    rec = dict(kind='blob', caller='%08X' % func_at_line(line),
               length_expr=ln[:60], buf=ptr[:60])
    if pid == 5318 and ln == '0':
        rec['dead'] = 'length 0, guarded by a constant-false local'
    raw.setdefault(pid, []).append(rec)
# the (entirely dead) 18-byte fixed-shape API, keyed by its second argument
# because the first is always 32118 and means nothing here
dead = {}
for m in re.finditer(r'\bsub_C6E650\(\s*(\d+)\s*,\s*(\d+)\s*,([^;{}]*)\)', src):
    ch, f16 = int(m.group(1)), int(m.group(2))
    line = src.count('\n', 0, m.start())
    dead.setdefault(ch, []).append(dict(caller='%08X' % func_at_line(line), field16=f16))

# ---------------------------------------------------------------- B: receivers
# The receive path is vfn[43] - see 17_packet_semantics.md section 17.8-1.
# This table used to point at vtable slot 40 (0x6F1310, 0x82DBC0, 0xA91D30),
# which is a *different* virtual method: slot 40 takes an int and sees 41/31
# ids, slot 43 takes a u16 and sees 96/107.  Every 's2c_receiver' derived from
# it was therefore attributed to the wrong function, which is why ids.S2C came
# out as {1,2,3,...} - values slot 40 happens to compare against - instead of
# real packet ids.  Slot 43 targets come from verify_slot43.py.
DISPATCHERS = {
    'TCP.Game':           (0xA25300, 'CLogicLayer_Game::OnReceivePacket'),
    'TCP.GamePlayGround': (0x979E30, 'CLogicLayer_GamePlayGround::OnReceivePacket'),
    'TCP.Lobby':          (0x6F4690, 'CInterfaceLayer_Lobby::OnReceivePacket'),
    'TCP.Room':           (0x80D250, 'CInterfaceLayer_Room::OnReceivePacket'),
    'TCP.ItemShop':       (0x6C9C10, 'CInterfaceLayer_ItemShop::OnReceivePacket'),
    'TCP.VSLobby':        (0xA60CD0, 'CInterfaceLayer_VSLobby::OnReceivePacket'),
    'P2P.Host':           (0xA4BE60, 'IFSP2PNetEventHandler::OnReceive'),
    # layer ONE of the dispatch, before the per-layer vfn[43] call.  Its 38
    # ids are the ones every interface inherits; a server that ignores them
    # leaves those packets unanswered.
    'TCP.BaseCommon':     (0x5ECE70, 'CInterfaceLayer::sub_5ECE70'),
}
recv = {}
for tag, (addr, desc) in DISPATCHERS.items():
    b = body(addr)
    # Two shapes carry ids: `case N:` labels, and - only in the lobby layer -
    # twelve `a2 == N` binary-search arms that the compiler emitted for the
    # sparse tail (3451, 3461, 3502, 5002, ...).  Matching only case labels
    # loses exactly those twelve, which is why TCP.Lobby came out at 84
    # instead of 96.
    arms = []
    for m in re.finditer(r'\bcase\s+(0[xX][0-9A-Fa-f]+|\d+)u?\s*:', b):
        arms.append((m.group(1), m.end()))
    for m in re.finditer(r'a2 == (\d+)', b):
        arms.append((m.group(1), m.end()))
    # NB: do not name this loop variable `raw` - `raw` is the module-level
    # dict of opaque sends built above, and shadowing it here silently turned
    # the merge step's raw.get(pid) into a string method.
    # Bound each arm's body at the next case label.  A fixed 500-character
    # window runs straight into the neighbouring case and borrows its handler:
    # the 21-id group `6017/6025/6026/6030/...` is `goto LABEL_133` and does
    # nothing, but the window reached `case 6039: sub_A6C560(...)` and every
    # one of those 21 ids was credited with sub_A6C560.  That is how VSLobby
    # came to look like it handled 156 ids when 84 is the real figure.
    arm_ends = sorted(a[1] for a in arms) + [len(b)]
    # NB: do NOT name this `starts`.  `starts` is the module-level list of
    # function markers that body() indexes into; shadowing it here meant the
    # second dispatcher in the loop got a body() that indexed a list of arm
    # offsets with a function index.  Same class of bug as `raw` below.
    label_ends = sorted(a[1] for a in arms)

    # `case A: case B: sub_X();` puts the call after B, not after A.  Taking
    # the body from each label's own end left every label but the last with an
    # empty tail - which is how 4002 and 6025 lost the handler they share with
    # 8008 and 8070.  Group the labels first, then read one body per group.
    groups, cur = [], [label_ends[0]]
    for a, c in zip(label_ends, label_ends[1:]):
        if b[a:c].strip().startswith('case'):
            cur.append(c)
        else:
            groups.append(cur)
            cur = [c]
    groups.append(cur)

    body_of = {}
    for g in groups:
        g_end = g[-1]
        nxt = next(e for e in arm_ends if e > g_end)
        for e in g:
            body_of[e] = b[g_end:nxt]

    for tok, end in sorted(arms, key=lambda x: x[1]):
        v = int(tok, 16) if str(tok).lower().startswith('0x') else int(tok)
        tail = body_of.get(end, '')
        # Four shapes do the work, and all four count:
        #   sub_XXXXXX(...)                 a plain function
        #   (*this)[n](...)                 a virtual call, slot index form
        #   (*(_DWORD *)this + N)           the same thing, byte-offset form
        #                                   (N/4 is the slot; 5202 uses 192 = 48)
        #   unknown_libname_NNN(...)        a library routine (8302 uses one)
        tgt = re.search(r'(sub_[A-F0-9]{6})\s*\(', tail)
        vs  = (re.search(r'\(\*this\)\[(\d+)\]', tail)
               or re.search(r'\(\*\(_DWORD \*\)this \+ (\d+)\)', tail))
        lib = re.search(r'(unknown_libname_\d+)\s*\(', tail)
        if tgt:   handler = tgt.group(1)
        elif vs:
            n = int(vs.group(1))
            handler = 'vslot+%s' % (n // 4 if n >= 4 and n % 4 == 0 else n)
        elif lib: handler = lib.group(1)
        else:     handler = 'inline'
        # An id can be recognised only so that it can be ignored.  An arm that
        # is `goto LABEL_133;` calls nothing, and the regexes above would still
        # match whatever label it jumps to, so look at the head first.
        head = ' '.join(tail.split())[:60]
        inert = (head.startswith('goto ') or head.startswith('return')
                 or head.startswith('break;'))
        handles = handler != 'inline' and not inert
        lst = recv.setdefault(v, [])
        if not any(x['disp'] == tag for x in lst):
            lst.append(dict(disp=tag, desc=desc, handler=handler,
                            handles=handles))

# ---------------------------------------------------------------- reachability
# "has a call site" is not "sends".  analysis/reachability.py walks the call
# graph from the PE's 1,236 static vtables plus WinMain and marks which
# functions the client can actually reach; 398 of the 410 send ids sit on a
# reachable path and 12 do not.  Attach that verdict to every blob site so the
# distinction survives into the data.
try:
    _reach = json.load(open('analysis/send_reachability.json'))
    _live = set(_reach['live_ids'])
    _both = set(_reach['both_ids'])
    _dead = set(_reach['dead_only_ids'])
except (OSError, ValueError):
    _live, _both, _dead = set(), set(), set()
for pid, sites in raw.items():
    for rec in sites:
        if pid in _dead:
            rec['reachable'] = False
            rec['why'] = 'no caller chain: the enclosing function is never invoked'
        elif pid in _live or pid in _both:
            rec['reachable'] = True

# ---------------------------------------------------------------- merge
allids = sorted(set(recv) | set(send) | set(raw))
db = []
for pid in allids:
    s, r, w = send.get(pid, []), recv.get(pid, []), raw.get(pid, [])
    dirs = []
    if s or w: dirs.append('C->S')
    if r:      dirs.append('S->C')
    db.append(dict(
        id=pid,
        direction='/'.join(dirs) or '?',
        c2s_composers=s,                       # typed fields, 5-byte header
        c2s_blob=w[:6], n_blob_sends=len(w),   # opaque, 5-byte header
        s2c_receivers=r,
        tx_size=(s[0]['size'] if s else None),
        payload_model=('composer-fields' if s else
                       ('opaque-blob' if w else None)),
    ))
json.dump(db, open('analysis/packet_db.json', 'w'), indent=1)
# the channel-space table is a separate artefact on purpose: nothing in it is
# a packet id
json.dump({'note': 'the dead 18-byte API, keyed by sub_C6E650 channel (always 32118)',
           'dead_fixed_sends': {str(k): v for k, v in sorted(dead.items())}},
          open('analysis/dead_fixed_sends.json', 'w'), indent=1)

print('packet ids in db      :', len(db))
print('  C->S only           :', sum(1 for p in db if p['direction'] == 'C->S'))
print('  S->C only           :', sum(1 for p in db if p['direction'] == 'S->C'))
print('  both                :', sum(1 for p in db if p['direction'] == 'C->S/S->C'))
print('  with composer       :', sum(1 for p in db if p['c2s_composers']))
print('  with opaque blob    :', sum(1 for p in db if p['c2s_blob']))
print('  with TCP receiver   :', sum(1 for p in db if any(x['disp'].startswith('TCP') for x in p['s2c_receivers'])))
print('  with P2P receiver   :', sum(1 for p in db if any(x['disp']=='P2P.Host' for x in p['s2c_receivers'])))
print('  NO receiver info    :', sum(1 for p in db if not p['s2c_receivers']))
