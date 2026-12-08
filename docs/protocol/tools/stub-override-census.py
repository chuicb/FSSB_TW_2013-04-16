#!/usr/bin/env python3
"""Check that every opcode the register calls a "stub" really is one -- and that
every opcode it calls discardable is not overridden by a mode-specific handler.

Why this exists
---------------
Pass 130 (defect `101`... `102`) found `AUDIT-gap-register.md` §4.1 saying that
`8204`, `8206`, `8264`, `8803`, `6036`, `6017`, `4002`, `6030`, `7095`, `8302`
and `9000` could all be "accepted and discarded" because the volumes declared
them empty stubs. What the volumes declare empty is a *vtable slot in one class*
-- `CLogicLayer_Game`'s base handlers. `CLogicLayer_GamePractice` and
`CLogicLayer_GamePlayGround` override those slots with real deserialisers, so
discarding the opcode loses state in exactly the mode it exists for.

The distinction is invisible to every other tool in this directory: the
dispatcher matrix in Vol 01 was always correct, and the per-opcode sections in
Vols 05-07 were always correct. Only the *register's summary row* collapsed
"this base-class slot is empty" into "this opcode does nothing".

What this tool enforces
-----------------------
  [A] the ten base slots the volumes call `{ ; }` really have empty bodies
  [B] each of the eight overridable opcodes has a non-empty override, located by
      the VA the volume cites, and that body does something (store / memcpy /
      send / call) -- not `{ ; }`
  [C] the three genuine stubs (`7095`, `8302`, `9000`) are empty where the volume
      says empty, and `9000`'s handler is not empty (it sets state) even though
      its *payload* is `0` B
  [D] the register does not call an overridden opcode discardable

Exit 0 only if all four hold.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIST = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
REGISTER = os.path.join(REPO, 'docs', 'protocol', 'AUDIT-gap-register.md')
VOL01 = os.path.join(REPO, 'docs', 'protocol', '01-transports-framing-and-crypto.md')

MARK = re.compile(r'^//----- \(([0-9A-F]{8})\)', re.M)

# The ten slots Vol 01 names as base-class `{ ; }` stubs, with the opcode each
# serves and the override the volumes attribute to it in practice / playground.
BASE_SLOTS = [
    ('8202', '00978AD0', '009A4BE0'),
    ('8252', '00978AE0', '009A4DD0'),
    ('8204', '00978AF0', '009A7590'),
    ('8206', '00978B00', '009A7750'),
    ('8264', '00978B10', '0099F700'),
    ('8803', '00978B20', '0099F910'),
    ('6017', '009850D0', '00982800'),
    ('4002', '009850E0', '00982FE0'),
    ('6030', '009850F0', '009822F0'),
    ('6036', '00985100', '00984A30'),
]
# Opcodes whose base slot is empty but whose override is real: these must NOT be
# described as discardable.
OVERRIDDEN = ['8204', '8206', '8264', '8803', '6017', '4002', '6030', '6036']
# Genuinely empty, once each, nowhere overridden.
REAL_STUBS = ['7095', '8302']
# Empty payload, but the handler is the state change.
PAYLOAD_ONLY = ['9000']


def load_bodies(path):
    raw = open(path, encoding='utf-8', errors='replace').read()
    marks = list(MARK.finditer(raw))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(raw)
        out[m.group(1)] = raw[m.end():end]
    return out


def inner_code(text):
    """The function body with comments, braces, semicolons and signature gone.

    The marker regex stops at `)`, so the first payload line is the rest of the
    `-----` rule; the signature follows it. Drop the rule, then the signature.
    """
    lines = [l for l in text.split('\n')
             if l.strip() and not l.lstrip().startswith('//')]
    while lines and set(lines[0].strip()) <= set('- '):
        lines = lines[1:]
    if lines and '(' in lines[0]:              # the signature line
        lines = lines[1:]
    code = '\n'.join(lines)
    code = re.sub(r'/\*.*?\*/', ' ', code, flags=re.S)
    return code


def is_empty(text):
    return re.sub(r'[\s;{}]', '', inner_code(text)) == ''


def effects(text):
    code = inner_code(text)
    return {
        'lines': len([l for l in code.split('\n') if l.strip()]),
        'store': bool(re.search(r'\)\s*=\s*[^=]', code)) or 'this +' in code,
        'memcpy': 'memcpy' in code,
        'send': bool(re.search(r'sub_C6E[0-9A-F]{4}\s*\(', code)),
        'call': bool(re.search(r'\bsub_[0-9A-F]{5,8}\s*\(', code)),
    }


def main():
    for p in (LIST, REGISTER, VOL01):
        if not os.path.exists(p):
            print('missing', p)
            return 2
    bodies = load_bodies(LIST)
    reg = open(REGISTER, encoding='utf-8').read()
    vol01 = open(VOL01, encoding='utf-8').read()
    fails = []

    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond:
            fails.append(msg)

    print('[A] the ten base-class slots Vol 01 calls `{ ; }` are empty')
    for op, base, over in BASE_SLOTS:
        b = bodies.get(base)
        chk(b is not None, 'sub_%s (%s base slot) exists in the listing' % (base, op))
        if b is None:
            continue
        chk(is_empty(b), 'sub_%s (%s) body is `{ ; }` only' % (base, op))
        # and Vol 01 really does call it a no-op in the row for this opcode
        # the dispatcher matrix is [slot, opcode, CLogicLayer_Game, PlayGround,
        # Practice] -- the BASE address is the third column. Matching anywhere in
        # the row passes when the change lands in a different class's column.
        rows = []
        for line in vol01.split('\n'):
            if not line.startswith('| `+'):
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) < 3 or cells[1] != '`%s`' % op:
                continue
            rows.append(cells)
        chk(len(rows) == 1, 'Vol 01 has exactly one dispatcher row for %s' % op)
        if rows:
            base_cell = rows[0][2]
            chk(re.search(r'0x0*%s\b' % base.lstrip('0'), base_cell) is not None,
                'the %s CLogicLayer_Game cell IS the empty base slot sub_%s (got %s)'
                % (op, base, base_cell))
            chk('no-op' in base_cell, 'Vol 01 marks the %s base slot `no-op`' % op)

    print('\n[B] every overridable opcode has a real, non-empty override')
    for op, base, over in BASE_SLOTS:
        b = bodies.get(over)
        chk(b is not None, 'sub_%s (%s override) exists in the listing' % (over, op))
        if b is None:
            continue
        chk(not is_empty(b), 'sub_%s (%s override) is NOT empty' % (over, op))
        eff = effects(b)
        chk(any(eff[k] for k in ('store', 'memcpy', 'send', 'call')),
            'sub_%s (%s) does something: %s' % (over, op, eff))
        # the override VA really is the one the volumes cite for this opcode
        # the volumes print `0x0099F910`, `0x00982800` -- always eight hex
        # digits after `0x`, so compare the digits, not a guessed prefix
        cited = [f for f in ('01-transports-framing-and-crypto.md',
                             '05-tcp-s2c-opcodes-00010-06299.md',
                             '07-tcp-s2c-opcodes-08000-40003.md')
                 if re.search(r'0x0*%s\b' % over.lstrip('0'),
                              open(os.path.join(REPO, 'docs', 'protocol', f),
                                   encoding='utf-8').read())]
        chk(bool(cited), 'the volumes cite %s as the %s override' % (over, op))

    print('\n[C] the genuine stubs are empty, and `9000` is a payload-only change')
    for op in REAL_STUBS:
        v = {'7095': None, '8302': '005EEF90'}[op]
        if v is None:
            chk('no `0x1BB7` case' in open(os.path.join(
                REPO, 'docs', 'protocol', '06-tcp-s2c-opcodes-06300-07999.md'),
                encoding='utf-8').read(),
                '7095 doc records that VSLobby has no 0x1BB7 arm')
        else:
            b = bodies.get(v)
            chk(b is not None and is_empty(b),
                'sub_%s (%s stub) is `{ ; }`' % (v, op))
    b9000 = bodies.get('00B0AEE0', '')
    chk(not is_empty(b9000), 'sub_B0AEE0 (9000) is NOT empty -- the payload is 0 B, '
                             'the handler sets state')
    chk('720895' in b9000, 'sub_B0AEE0 (9000) carries the 12x12 slot clear (720895)')

    print('\n[D] the register no longer calls an overridden opcode discardable')
    sec41 = reg.split('### 4.1')[1].split('\n---\n')[0]
    for op in OVERRIDDEN:
        chk(not re.search(r'\b%s\b[^\n|]{0,40}discard' % op, sec41)
            and not re.search(r'discard[^\n|]{0,40}\b%s\b' % op, sec41),
            'no sentence makes %s discardable without qualifying it' % op)
    chk('may be accepted and\ndiscard' not in reg,
        'the blanket "accept and discard" sentence is gone')
    chk('The three genuine ones are' in reg,
        'the register names the genuinely empty set explicitly')

    print('\nstub/override census: %d fail' % len(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
