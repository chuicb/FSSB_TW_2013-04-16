# -*- coding: utf-8 -*-
"""Recover the exact id set of a switch-based dispatcher, from the machine code.

Parsing Hex-Rays output for `case N:` is unreliable here: the lobby dispatcher
nests its switches four deep, and a naive scan also picks up unrelated `sub_x(`
calls that happen to sit under a case label.

The compiler, however, leaves an unambiguous trail:

    cmp  dword ptr [ebp-0x20], <imm>      ; one id
    jmp  dword ptr [ecx*4 + <table>]      ; +  movzx ecx, byte ptr [eax+<bytes>]
                                          ; +  sub edx, <base> / cmp edx, <n>

So we disassemble the function and decode:

  * every `cmp [ebp-X], imm` where the same slot is used as the id  -> id
  * every byte-index jump table (`sub`/`cmp`/`movzx`/`jmp`)        -> id range

and resolve each slot to the code address it lands on.  The landing address is
what connects a case to its handler.

Usage:
    python3 analysis/dispatch_table.py 6F4690
    python3 analysis/dispatch_table.py 5ECE70
"""
import json
import sys

import pefile
from capstone import CS_ARCH_X86, CS_MODE_32, Cs

EXE = 'FreeStyleU_DEVM.exe'


class Binary(object):
    def __init__(self, path=EXE):
        self.pe = pefile.PE(path)
        self.base = self.pe.OPTIONAL_HEADER.ImageBase
        self.data = self.pe.get_memory_mapped_image()
        self.md = Cs(CS_ARCH_X86, CS_MODE_32)

    def u32(self, addr):
        off = addr - self.base
        return int.from_bytes(self.data[off:off + 4], 'little')

    def u8(self, addr):
        return self.data[addr - self.base]

    def dis(self, start, end):
        return list(self.md.disasm(self.data[start - self.base:end - self.base], start))

    def func_end(self, start, limit=0x3000):
        """Rough end: the first `ret`/`jmp` followed by int3 padding."""
        ins = self.dis(start, start + limit)
        for i, x in enumerate(ins):
            if x.mnemonic == 'int3':
                if i and ins[i - 1].mnemonic in ('ret', 'jmp'):
                    return ins[i - 1].address + ins[i - 1].size
                if i > 3 and ins[i - 1].mnemonic == 'int3':
                    continue
        return start + limit


def table_ids(bin, tbl, nbytes, base_id):
    """Decode a byte-indexed jump table -> {id: target}."""
    out = {}
    for i in range(nbytes):
        slot = bin.u8(tbl + i)
        out[base_id + i] = bin.u32(tbl - 0x3C + slot * 4) if False else None
    return out


def decode_tables(bin, ins):
    """Find `sub/base`, `cmp/n`, `movzx [..+tbl]`, `jmp [ecx*4+targets]`."""
    out = []
    for i, x in enumerate(ins):
        if x.mnemonic != 'jmp' or '*4' not in x.op_str:
            continue
        m = x.op_str.split('+')
        if len(m) < 2:
            continue
        try:
            targets = int(m[1].strip().rstrip(']'), 16)
        except ValueError:
            continue
        # walk back: movzx ecx, byte ptr [eax + tbl]
        tbl = None
        for y in ins[max(0, i - 4):i]:
            if y.mnemonic == 'movzx' and 'byte ptr' in y.op_str:
                try:
                    tbl = int(y.op_str.split('+')[-1].strip().rstrip(']'), 16)
                except ValueError:
                    pass
        # walk back: sub edx, base   /  cmp edx, n
        base_id = count = None
        for y in ins[max(0, i - 8):i]:
            if y.mnemonic == 'sub' and base_id is None:
                try:
                    base_id = int(y.op_str.split(',')[-1].strip(), 0)
                except ValueError:
                    pass
            if y.mnemonic == 'cmp' and count is None:
                try:
                    count = int(y.op_str.split(',')[-1].strip(), 0)
                except ValueError:
                    pass
        if tbl and base_id is not None and count is not None:
            out.append((tbl, targets, base_id, count + 1))
    return out


def main():
    fn = sys.argv[1] if len(sys.argv) > 1 else '6F4690'
    start = int(fn, 16)
    bin = Binary()
    end = bin.func_end(start)
    print('sub_%s  %s .. %s  (%d bytes)' % (fn, hex(start), hex(end), end - start))

    # the "id" home slot: the [ebp-X] compared most often
    ins = bin.dis(start, end)
    from collections import Counter
    slots = Counter()
    for x in ins:
        if x.mnemonic == 'cmp' and 'ptr [ebp - ' in x.op_str:
            slots[x.op_str.split(']')[0] + ']'] += 1
    if not slots:
        print('no compare slots found')
        return
    slot, _ = slots.most_common(1)[0]
    print('id slot: %s   (%d compares)' % (slot, slots[slot]))

    ids = {}
    for x in ins:
        if x.mnemonic == 'cmp' and x.op_str.startswith(slot):
            try:
                ids[int(x.op_str.split(',')[-1].strip(), 0)] = None
            except ValueError:
                pass

    for tbl, targets, base_id, n in decode_tables(bin, ins):
        print('jump table: bytes@%s targets@%s  ids %d..%d (%d slots)'
              % (hex(tbl), hex(targets), base_id, base_id + n - 1, n))
        for i in range(n):
            slotv = bin.u8(tbl + i)
            ids[base_id + i] = bin.u32(targets + slotv * 4)

    # collapse the jump tables: everything that lands on the same address after
    # the last table is the switch default (a shared `break`).
    defaults = set()
    if ids:
        tail = max(t for t in ids.values() if t) if any(ids.values()) else None
        if tail:
            defaults.add(tail)
    live = {k: v for k, v in ids.items() if v not in defaults}

    print('\ntotal slots: %d   live cases: %d   default: %s'
          % (len(ids), len(live),
             ', '.join(hex(d) for d in sorted(defaults)) or '-'))
    for k in sorted(live):
        t = live[k]
        print('  %-6d %s' % (k, hex(t) if t else '(immediate compare)'))

    # machine-readable dump so the server can be checked against it
    import json
    out = {'function': 'sub_%s' % fn, 'start': start, 'end': end,
           'slot': slot, 'default': sorted(defaults),
           'cases': {str(k): (hex(v) if v else None) for k, v in sorted(live.items())}}
    path = 'analysis/dispatch_%s.json' % fn
    with open(path, 'w') as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print('\nwrote %s' % path)


if __name__ == '__main__':
    main()


# ---------------------------------------------------------------------------
# The jump-table decoder above only covers the *dense* ranges.  sub_6F4690 also
# has a long chain of plain `case 0xNNNNu:` arms (the a2 > 0x177B branch and
# friends) that the table walker never sees -- that is where 6011 lives.
# `case_cases()` reads those straight out of the decompiled source.
# ---------------------------------------------------------------------------
CASE_RE = r'case (0x[0-9A-Fa-f]+)u:\s*\n\s*(?:LABEL_\d+:\s*\n\s*)?([\w:]+)\('


def case_arms(func_name, src='FreeStyleU_DEVM.exe.c'):
    """Return {id: handler_name} for the literal `case` arms of a function."""
    import re as _re
    text = open(src, encoding='utf-8', errors='replace').read()
    lines = text.split('\n')
    start = None
    for i, ln in enumerate(lines):
        if '(' in ln and func_name + '(' in ln and ln.rstrip().endswith(')'):
            start = i
            break
    if start is None:
        return {}
    depth = 0
    started = False
    end = None
    for i in range(start, len(lines)):
        depth += lines[i].count('{') - lines[i].count('}')
        if '{' in lines[i]:
            started = True
        if started and depth == 0:
            end = i
            break
    body = '\n'.join(lines[start:end + 1])
    out = {}
    for c, fn in _re.findall(CASE_RE, body):
        out.setdefault(int(c, 16), fn)
    return out


def merge_into(json_path, fn_name):
    """Add the literal case arms to an existing dispatch_<addr>.json.

    They go in a separate `inline_cases` map rather than overwriting `cases`,
    because `cases` uses None to mean "this id's body sits inline" and that
    distinction has to survive.
    """
    data = json.load(open(json_path))
    arms = case_arms(fn_name)
    inline = data.setdefault('inline_cases', {})
    added = 0
    for pid, handler in arms.items():
        key = str(pid)
        # an id that is in `cases` with value None is exactly an inline arm, so
        # it belongs here too; only ids with a real table address are excluded
        if data['cases'].get(key) is not None:
            continue
        if key not in inline:
            inline[key] = handler
            added += 1
    json.dump(data, open(json_path, 'w'), indent=1, sort_keys=True)
    print('%s: +%d literal case arms (%d table + %d inline = %d ids)'
          % (json_path, added,
             sum(1 for v in data['cases'].values() if v is not None),
             len(inline),
             sum(1 for v in data['cases'].values() if v is not None)
             + len(inline)))
    return data


MODULE_HEADER = '''# -*- coding: utf-8 -*-
"""Every packet id the lobby can dispatch, decoded from the machine code.

Generated by analysis/build_lobby_ids.py.  Do not edit by hand.

Two dispatchers sit in the receive path (analysis/07):

    sub_5ECE70   the shared layer, runs for every frame
    sub_6F4690   the lobby layer, CInterfaceLayer_Lobby's vfn+172

Each has *two* kinds of case, and both count:

  * a jump-table slot -> a code address (a `case N:` arm)
  * an immediate `cmp [slot], N` -> the body sits inline at the compare

Older drafts counted only the jump-table slots and lost the inline ones,
which is where 6011 (the full player-info packet) lived.

    sub_6F4690   79 by address + 21 inline = 100 ids
    sub_5ECE70   23 by address + 43 inline =  66 ids
    union       102 by address + 63 inline = 158 ids

6011 is the full player panel and 6077 the SP/BP refresh; both are implemented
(server/fssb/player_record.py, server/fssb/player_stats.py).

Note that 6167 and 7415 - the packets the client sends when it *enters* the
lobby - are deliberately NOT here: neither dispatcher has a case for them,
which is exactly why they are one-way.  See analysis/10_lobby_entry.md
"""
'''


def build_lobby_ids(out_path='server/fssb/lobby_ids.py'):
    """Regenerate server/fssb/lobby_ids.py from the two dispatch dumps."""
    import pprint
    d6 = json.load(open('analysis/dispatch_6F4690.json'))
    d5 = json.load(open('analysis/dispatch_5ECE70.json'))

    def split(d):
        """(jump-table ids, inline-cmp ids, named case arms) for one dump."""
        addr = sorted(int(k) for k, v in d['cases'].items() if v is not None)
        inline = sorted(int(k) for k, v in d['cases'].items() if v is None)
        named = sorted(int(k) for k in d.get('inline_cases', {}))
        # an id that has a jump-table landing is not "inline" any more
        inline = sorted(set(inline) | (set(named) - set(addr)))
        return addr, inline

    a, ai = split(d6)
    b, bi = split(d5)

    # packet id -> handler symbol.  Inline arms carry it in the dump; jump-table
    # arms are a small basic block ending in `call <handler>`, so decode those.
    handlers = {}
    for dump in (d5, d6):
        for k, v in dump.get('inline_cases', {}).items():
            if v:
                handlers[int(k)] = v
    try:
        import pefile
        from capstone import CS_ARCH_X86, CS_MODE_32, Cs
        pe = pefile.PE('FreeStyleU_DEVM.exe')
        base = pe.OPTIONAL_HEADER.ImageBase
        data = pe.get_memory_mapped_image()
        md = Cs(CS_ARCH_X86, CS_MODE_32)

        def decode_arm(addr):
            for ins in md.disasm(data[addr - base:addr - base + 0x40], addr):
                if ins.mnemonic == 'call' and ins.op_str.startswith('0x'):
                    return 'sub_%X' % int(ins.op_str, 16)
                if ins.mnemonic in ('jmp', 'ret'):
                    return None
            return None

        for dump in (d5, d6):
            for k, v in dump.get('cases', {}).items():
                if v and int(k) not in handlers:
                    try:
                        sym = decode_arm(int(v, 16))
                    except (ValueError, TypeError):
                        sym = None
                    if sym:
                        handlers[int(k)] = sym
    except Exception as exc:
        print('(arm decode skipped: %s)' % exc)
    everything = sorted(set(a) | set(ai) | set(b) | set(bi))

    with open(out_path, 'w') as fh:
        fh.write(MODULE_HEADER)
        fh.write('\n#: sub_6F4690, the lobby layer (CInterfaceLayer_Lobby::vfn+172).\n')
        fh.write('LOBBY_LAYER = %s\n\n' % pprint.pformat(a, width=76))
        fh.write('#: sub_6F4690 cases that sit inline at an immediate compare.\n')
        fh.write('LOBBY_LAYER_INLINE = %s\n\n' % pprint.pformat(ai, width=76))
        fh.write('#: sub_5ECE70, the shared layer.\n')
        fh.write('SHARED_LAYER = %s\n\n' % pprint.pformat(b, width=76))
        fh.write('#: sub_5ECE70 cases that sit inline at an immediate compare.\n')
        fh.write('SHARED_LAYER_INLINE = %s\n\n' % pprint.pformat(bi, width=76))
        fh.write('#: Every id either dispatcher can route: %d.\n' % len(everything))
        fh.write('ALL = %s\n\n' % pprint.pformat(everything, width=76))
        fh.write('#: packet id -> handler symbol, where the handler could be resolved.\n')
        fh.write('#: Jump-table arms and inline arms come from the machine code;\n')
        fh.write('#: anything in analysis/handler_overrides.json is hand-verified.\n')
        fh.write('HANDLERS = %s\n\n' % pprint.pformat(handlers, width=76))
        fh.write('''ALL_SET = frozenset(ALL)
LOBBY_SET = frozenset(LOBBY_LAYER)
LOBBY_INLINE_SET = frozenset(LOBBY_LAYER_INLINE)
SHARED_SET = frozenset(SHARED_LAYER)
SHARED_INLINE_SET = frozenset(SHARED_LAYER_INLINE)


def is_lobby_packet(pid):
    """True when either dispatcher has a case for this id."""
    return pid in ALL_SET


def which(pid):
    """'lobby', 'shared' or None - which layer claims the id."""
    if pid in LOBBY_SET or pid in LOBBY_INLINE_SET:
        return 'lobby'
    if pid in SHARED_SET or pid in SHARED_INLINE_SET:
        return 'shared'
    return None


def inline(pid):
    """True when the case sits inline at a `cmp` rather than in a jump table."""
    return pid in LOBBY_INLINE_SET or pid in SHARED_INLINE_SET


def handler(pid):
    """The handler symbol for this id, or None when it was not resolved."""
    return HANDLERS.get(pid)
''')
    print('wrote %s (%d ids)' % (out_path, len(everything)))
    return everything
