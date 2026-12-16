"""Follow only the build's straight-line opcode arithmetic and integer switch tables.

An integer bit mask represents the possible 16-bit selectors reaching a PC. Calls
are *not* followed; all non-selector conditions may take either edge. This is a
static index of candidates, not an emulator and not a protocol state machine.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from functools import cache, lru_cache

from client import BASE, Client, require
from wire import COPY, integer, reads

ALL = (1 << 65536) - 1
GAME, VS = 0xA28430, 0xA60CD0
COMMON, EXTRA = 0x5ECE70, 0x5EB290
# PE locals receiving opcode, data pointer and size at each non-UI drain.
DRAINS = {
    GAME: ('[ebp - 0x14]', '[ebp - 0x10]', '[ebp - 0x2020]'),
    VS: ('[ebp - 8]', '[ebp - 4]', '[ebp - 0x2014]'),
}


@dataclass(frozen=True)
class Selector:
    bias: int = 0  # expression is unsigned(opcode - bias)
    table: int = 0  # optional first-level byte index


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def less(x):
    return (1 << max(0, min(x, 65536))) - 1


@lru_cache(maxsize=1024)
def branch(ins, bias, limit):
    lt, le = less(bias + limit), less(bias + limit + 1)
    eq = le ^ lt
    # ja/jae/jb/jbe compare unsigned; values below bias wrap to large unsigned.
    below = lt & ~less(bias)
    through = le & ~less(bias)
    return {
        'je': eq,
        'jne': ALL ^ eq,
        'jg': ALL ^ le,
        'jge': ALL ^ lt,
        'jl': lt,
        'jle': le,
        'ja': ALL ^ through,
        'jae': ALL ^ below,
        'jb': below,
        'jbe': through,
    }[ins]


@lru_cache(maxsize=8192)
def operand(s):
    return s.split('ptr ')[-1]


def value(env, src):
    arg = operand(src)
    if arg in env:
        return env[arg]
    # Only table lookups and vtable accesses need memory provenance.
    match = re.fullmatch(r'\[(e\w\w)(?: \+ (\w+))?\]', arg)
    if not match:
        return None
    base = env.get(match[1])
    add = integer(match[2] or '0')
    if base == 'this' and add == 0:
        return 'vt'
    if base == 'vt' and add is not None:
        return f'v{add // 4}'
    if isinstance(base, Selector) and src.startswith('byte ptr') and add and add >= BASE:
        return Selector(base.bias, add)
    return None


def table_targets(c, env, arg, mask):
    m = re.fullmatch(r'dword ptr \[(e\w\w)\*4 \+ (0x[0-9a-f]+)\]', arg)
    require(m and isinstance(env.get(m[1]), Selector), f'unresolved jump {arg}')
    key = env[m[1]]
    require(mask.bit_count() < 4096, 'unbounded jump table')
    targets = defaultdict(int)
    for op in bits(mask):
        index = op - key.bias
        require(0 <= index < 4096, f'{arg}: index {index}')
        if key.table:
            index = c.pe[key.table - BASE + index]
        targets[c.u32(int(m[2], 16) + 4 * index)] |= 1 << op
    return targets


def walk(c: Client, fn: int, selected=ALL, inner=None):
    """Return per-call selector sets and tagged arguments. Masks are merged by call site."""
    slot, buf, length = DRAINS.get(fn, ('[ebp + 8]', '[ebp + 0xc]', '[ebp + 0x10]'))
    env = {'ecx': 'this', slot: Selector(), buf: 'data', length: 'size'}
    entry = fn
    if fn == 0xA4BE60:  # host: opcode from decomposer rather than a stack argument
        env = {'[ebp + 8]': 'data', '[ebp - 8]': Selector()}
        entry = 0xA4BEA9
    if fn in DRAINS:
        code = c.asm(fn)
        start = next(i for i, (_, ins, s) in enumerate(code) if (ins, s) == ('call', '0xc6e6a0')) + 1
        entry = code[start][0]
        env['[ebp - 0x2048]' if fn == GAME else '[ebp - 0x2018]'] = 'this'
    return follow(c, fn, entry, env, selected, inner)


def follow(c: Client, fn: int, entry: int, env: dict, selected=ALL, inner=None):
    """Seed the same bounded selector walk at a known block (also used for animation switches)."""
    code = c.asm(fn)
    index = {va: j for j, (va, _, _) in enumerate(code)}
    pending = [(index[entry], selected, env.copy(), [], None)]
    seen = defaultdict(int)
    calls = defaultdict(int)
    tables = set()
    while pending:
        j, mask, env, args, flag = pending.pop()
        while mask:
            va, ins, text = code[j]
            mask &= ~seen[j]
            if not mask:
                break
            seen[j] |= mask
            j += 1
            dst, _, src = text.partition(', ')
            if ins in ('ret', 'int3'):
                break
            if ins == 'jmp':
                if text.startswith('0x'):
                    j = index[int(text, 16)]
                    continue
                tables.add(va)
                if inner and va == inner[0]:
                    # A second switch on the first body DWORD, *not* on the
                    # packet ID or local UI command. The caller splits cases.
                    _, table, maximum, case = inner
                    require(
                        text.endswith(f'*4 + {table:#x}]')
                        and code[j - 4][1] == 'cmp'
                        and code[j - 4][2].endswith(', ' + str(maximum))
                        and code[j - 3][1] == 'ja',
                        f'nested table {va:X}',
                    )
                    j = index[c.u32(table + 4 * case)]
                    continue
                for target, subset in table_targets(c, env, text, mask).items():
                    pending.append((index[target], subset, env.copy(), args.copy(), None))
                break
            if ins.startswith('j'):
                selected = branch(ins, *flag) if flag is not None else ALL
                if mask & selected:
                    pending.append((index[int(text, 0)], mask & selected, env.copy(), args.copy(), flag))
                if flag is not None:
                    mask &= ~selected
                continue
            if ins in ('mov', 'movzx', 'movsx', 'lea'):
                name = operand(dst)
                if name.startswith('[ebp ') or name in ('eax', 'ecx', 'edx', 'esi', 'edi', 'ebx'):
                    env[name] = value(env, src) if ins != 'lea' else None
            elif ins in ('cmp', 'test'):
                x = value(env, dst)
                y = 0 if ins == 'test' and dst == src else integer(src)
                flag = (x.bias, y) if isinstance(x, Selector) and y is not None else None
            elif ins == 'push':
                args.append(value(env, dst))
            elif ins == 'call':
                if text == '0xfe0dd0':  # __chkstk preserves ecx
                    continue
                target = integer(text) or env.get(text) or 'indirect'
                pos = args[::-1].index('data') + 1 if 'data' in args else 0
                calls[va, target, pos] |= mask
                # These no-stack-argument getters occur *after* arguments have been
                # prepared for the next call. Do not attribute that packet to them.
                if target in (0x68E9F0, 0x7218A0, 0xAE7110) or (fn == GAME and target == 'v109'):
                    calls.pop((va, target, pos))
                else:
                    args = []
                flag = None
                env.update(eax=None, edx=None, ecx=None)
            elif ins in ('sub', 'add', 'xor', 'and', 'or', 'inc', 'dec'):
                reg = operand(dst)
                x, y = env.get(reg), integer(src)
                flag = None
                if ins == 'sub' and isinstance(x, Selector) and y is not None:
                    env[reg] = Selector(x.bias + y)
                    flag = (x.bias, y)
                else:
                    env[reg] = None
    return calls, tables


def dispatchers(c):
    yield COMMON, 'Common', 'CInterfaceLayer_Login'
    yield EXTRA, 'Shared', 'CInterfaceLayer_Lobby'
    yield 0x8A9360, 'TournamentAlt', 'CInterfaceLayer_Tournament'
    yield GAME, 'GameLogic', 'CLogicLayer_Game'
    yield VS, 'VSLogic', 'CLogicLayer_VSLobby'
    for name, vt in sorted(c.vt.items()):
        if not name.startswith('CInterfaceLayer_'):
            continue
        fn = c.u32(vt + 172)
        if fn not in c.line or 'CInterfaceLayer_' not in c.sigs[fn]:
            continue
        # A wrapped signature is not evidence of work. Skip empty slots and Shared-only
        # relays, but retain Mission (ADC410): it calls Shared *and* Common.
        if any(op == 'call' and arg != hex(EXTRA) for _, op, arg in c.asm(fn)):
            yield fn, name[16:], name


@dataclass(frozen=True, order=True)
class Route:
    op: int
    scope: str
    entry: int
    pc: int
    fn: int
    arg: int
    note: str = ''


def virtuals(c, scope, cls, slot):
    if scope in ('Common', 'Shared'):
        names = [
            k
            for k, vt in c.vt.items()
            if k.startswith('CInterfaceLayer_') and 'CInterfaceLayer_' in c.sigs.get(c.u32(vt + 172), '')
        ]
        if scope == 'Shared':
            names = [k for k in names if any('sub_5EB290(' in s for s in c.body(c.u32(c.vt[k] + 172)))]
    elif scope == 'GameLogic':
        names = ['CLogicLayer_Game', 'CLogicLayer_GamePractice', 'CLogicLayer_GamePlayGround']
    else:
        names = [cls]
    targets = defaultdict(list)
    for name in names:
        targets[c.u32(c.vt[name] + slot * 4)].append(name.split('_', 1)[1])
    for target, owners in sorted(targets.items()):
        require(target in c.line, f'unknown slot +{slot * 4} {target:x}')
        note = f'v{slot}'
        if len(targets) > 1:
            note += '/' + (','.join(sorted(owners)) if len(owners) < 5 else 'base')
        yield target, note


def game_ui_slot(c):
    # L826252: logic +436 chooses a UI layer; then call UI +236.
    implementations = set()
    for layer in ('Game', 'GamePractice', 'GamePlayGround'):
        getter = c.u32(c.vt['CLogicLayer_' + layer] + 436)
        match = re.search(r'\+ 44\)\)\(v2, (\d+)\);', '\n'.join(c.body(getter)))
        require(match and factory(c)[int(match[1])] == 'CInterfaceLayer_' + layer, 'UI getter')
        implementations.add(c.u32(c.vt[factory(c)[int(match[1])]] + 236))
    require(len(implementations) == 1, 'Game UI v59')
    return implementations.pop()


def routes(c):
    rtti = {n.decode() for n in re.findall(rb'\.\?AV(CInterfaceLayer_\w+)@@', c.pe)}
    require(len(rtti) == 113 and rtti <= c.vt.keys(), 'missing UI vtables')
    results, stats = [], []
    for fn, scope, cls in dispatchers(c):
        calls, tables = walk(c, fn)
        byid = defaultdict(list)
        for (pc, target, pos), mask in sorted(calls.items()):
            if mask.bit_count() > 512:  # e.g. unconditional sub_5EB290, loop bookkeeping
                continue
            for op in bits(mask):
                byid[op].append((pc, target, pos))
        # IDA includes entries for default holes in three sparse jump tables.
        text = '\n'.join(c.body(fn))
        labels = {
            int(n, 0)
            for n in re.findall(r'(?:case |a2 == |a2 != )(0x[\da-fA-F]+|\d+)u?\b', text)
            if int(n, 0) > 500
        }
        holes = labels - byid.keys()
        require(
            len(holes) == {0x65AD90: 83, 0x771450: 260, 0x867CB0: 153}.get(fn, 0), scope + ' switch mismatch'
        )
        stats.append((scope, fn, len(tables), len(labels), len(holes), len(byid), 'sub_5EB290(' in text))
        for op, actions in byid.items():
            if scope == 'PopupInviteTournament':
                # 3016/17 read inline from the original +172 method's second arg.
                sites = {a[0] for a in actions}
                seen = [pc for pc, _ in reads(c, fn, 2) if pc in sites]
                require(len(seen) == {3016: 1, 3017: 4, 3018: 0}[op], 'inline tournament')
                results.append(Route(op, scope, fn, actions[0][0], fn, 2 if seen else 0, 'inline'))
                continue
            if not any(pos for _, _, pos in actions):
                results.append(Route(op, scope, fn, actions[0][0], fn, 0, 'inline'))
                continue
            for pc, target, pos in actions:
                if not pos:
                    continue
                if target == 'indirect' and pc == 0xA29070:
                    results.append(Route(op, scope, fn, pc, game_ui_slot(c), pos, 'UI.v59'))
                elif target == 'indirect':
                    note = {0x5ED6CF: 'UI24', 0xA61998: 'UI62'}[pc]
                    results.append(Route(op, scope, fn, pc, 0, 0, note))
                elif isinstance(target, str):
                    for implementation, note in virtuals(c, scope, cls, int(target[1:])):
                        results.append(Route(op, scope, fn, pc, implementation, pos, note))
                else:
                    require(target in c.line, hex(target))
                    symbol = c.sigs[target].split('(')[0].split()[-1].split('::')[-1].lstrip('*')
                    require(
                        f'sub_{target:X}(' in text or (symbol + '(') in text, f'{scope}: no IDA call {target:X}'
                    )
                    results.append(Route(op, scope, fn, pc, target, pos))
    # A former misclassification tagged no-argument singleton getters as
    # consumers. Require enough callee-cleaned stack bytes for the buffer.
    for fn, pos in {(r.fn, r.arg) for r in results if r.arg}:
        require(
            any(ins == 'ret' and (integer(arg) or 0) >= 4 * pos for _, ins, arg in c.asm(fn)),
            f'{fn:X}: argument {pos} not in callee frame',
        )
    return sorted(results), stats


def direct(c, r):
    if not r.arg:
        return []
    events = reads(c, r.fn, r.arg)
    if r.note != 'inline':
        return events
    calls, _ = walk(c, r.entry, 1 << r.op)
    sites = {pc for pc, _, _ in calls}
    return [(pc, t) for pc, t in events if pc in sites]


@lru_cache(maxsize=1)
def factory(c):
    """Numeric layer index -> C++ type in CGameFactoryImp::sub_59B7B0."""
    result = {}
    for i in range(c.line[0x59B7B0], c.stops[0x59B7B0]):
        if match := re.search(r'case (\d+):', c.lines[i]):
            cls = re.search(r'(CInterface\w+)::possible_ctor_or_dtor', c.lines[i + 3])
            require(cls, f'factory constructor {i}')
            result[int(match[1])] = cls[1]
    require(set(result) == set(range(108)), 'UI factory')
    return result


@cache
def subcommand(c, fn, command):
    """Filter a UI +160 method's primitive reads by *local* command, not TCP ID."""
    if fn == 0x7FE1C0 and command in (1, 2):
        # L570636–570641 sets v24[396]=1 unless the *local* command is 9 or 10.
        require(
            'a2 != 9 && a2 != 10' in c.lines[570637] and 'sub_7FF510(v24, a2, a3, a4)' in c.lines[570641],
            'Result command split',
        )
        return [('→7FF510' + label, events) for label, events in command_reads(c, 0x7FF510, command)]
    nested = {(0x607560, 0): (0x60792F, 0x607FA8, 3), (0x8FD2C0, 1): (0x8FD32B, 0x8FDFD4, 4)}
    if (fn, command) not in nested:
        return command_reads(c, fn, command)
    result = []
    info = nested[fn, command]
    for case in range(info[2] + 1):
        for suffix, events in command_reads(c, fn, command, info + (case,)):
            result.append((f'·首值{case}' + suffix, events))
    return result


def command_reads(c, fn, command, inner=None):
    calls, tables = walk(c, fn, 1 << command, inner)
    if inner is not None:
        require(inner[0] in tables, 'nested switch not reached')
    sites = {pc for pc, _, _ in calls}
    direct = tuple((pc, s) for pc, s in reads(c, fn, 2) if pc in sites)
    result = [('', direct)] if direct else []
    for pc, target, arg in sorted(calls):
        if not arg:
            continue
        if target == 'v69' and command == 0:
            # Chat in Game, Practice and PlayGround. Resolve +276 on the
            # vtable that supplied +160, not on the original logic object.
            owners = [c.vt[k] for k in factory(c).values() if k in c.vt and c.u32(c.vt[k] + 160) == fn]
            require(len(owners) == 1, 'ambiguous UI chat handler')
            target = c.u32(owners[0] + 276)
        if pc == 0x686235 and target == 'indirect':
            require('v5, 1, Src, (unsigned __int16)a4' in c.lines[406485], 'PopupRelax command')
            popup = c.u32(c.vt[factory(c)[72]] + 160)
            result.extend(
                (f'→72.PopupRelax:1→{popup:X}' + suffix, ev) for suffix, ev in subcommand(c, popup, 1)
            )
        elif target in c.line and (ev := reads(c, target, arg)):
            result.append((f'→{target:X}', tuple(ev)))
        elif target in {0x6974B0, 0x6A38A0, 0x687D60, 0x697490, 0x69F1C0}:
            # These five adapters forward the original buffer, including
            # 69F1C0 -> Result command 1/2 in L417731/417742.
            result.extend((f'→{target:X}→' + suffix.lstrip('→'), ev) for suffix, ev in forwards(c, target, arg))
    result = list(dict.fromkeys(result))
    return result or [('', ())]


@cache
def forwards(c, fn, pos):
    """One more edge with the original buffer for targets without a direct trace."""
    if fn in (COMMON, 0x5EB9C0):  # dispatcher references, not a new local command
        label = 'Common' if fn == COMMON else 'UI76/TournamentAlt'
        return [(label, ())]
    tag = f'dword ptr [ebp + {4 * (pos + 1):#x}]' if pos > 1 else 'dword ptr [ebp + 8]'
    code = c.asm(fn)
    body = '\n'.join(c.body(fn))
    found = set()
    for j, (pc, ins, arg) in enumerate(code):
        if ins != 'mov' or not arg.endswith(', ' + tag) or code[j + 1][1:] != ('push', arg.split(', ')[0]):
            continue
        k = next(n for n in range(j + 2, len(code)) if code[n][1] == 'call')
        target = code[k][2]
        if target == COPY:
            if fn in (0x5F8090, 0xA2F3D0, 0x5FD970, 0x5EE1E0, 0x9A7590):
                found.add(('整段複製', ((code[k][0], 'n'),)))
        elif integer(target) in c.line:
            sub = integer(target)
            argpos = 1 + sum(m == 'push' for _, m, _ in code[j + 2 : k])
            found.add((f'→{sub:X}', tuple(reads(c, sub, argpos))))
        elif code[k - 1][2].endswith(('+ 0xa0]', '+ 0xac]')):
            slot = 160 if code[k - 1][2].endswith('+ 0xa0]') else 172
            command = integer(code[j + 2][2])
            require(command is not None and code[j + 2][1] == 'push', f'command {pc:X}')
            receivers = set(re.findall(r'\+ ' + str(slot) + r'\)\)\(\s*(\w+),\s*' + str(command) + r',', body))
            lookups = re.findall(r'(\w+) = .*?\+ 44\)\)\(\w+, (\d+)\);', body)
            if fn == 0x5FBEB0 and 'v7 = result;' in body:
                receivers.add('result')
            layers = {int(n) for var, n in lookups if var in receivers}
            require(layers, f'UI command {fn:X}: {receivers} {lookups} {command}')
            for n in layers:
                cls = factory(c)[n]
                entry = c.u32(c.vt[cls] + slot)
                label = f'{n}.{cls[16:]}:{command}→{entry:X}'
                if slot == 172:
                    found.add(('v43 ' + label, ()))
                else:
                    for extra, events in subcommand(c, entry, command):
                        found.add((label + extra, events))
    return sorted(found)
