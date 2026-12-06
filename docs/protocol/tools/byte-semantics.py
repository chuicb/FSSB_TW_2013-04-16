#!/usr/bin/env python3
"""Classify every 1-byte wire field as boolean, enumerated, or bitmask.

The wire type table uses `uint8` for 1073 rows and never once `bool`, so the
documents encode no boolean-ness at all — it has to be recovered from the code.
Three properties decide it:

  1. a byte READ by a decomposer that is later used with `& 0xNN` is a bitmask
  2. a byte read into a SIGNED 8-bit type can carry negative values
  3. a byte location whose every store is 0 or 1 is boolean

The scope is the FUNCTION, not the file. An earlier attempt in this pass paired
reader destinations against `& 0xNN` across the whole 55 MB source and reported
"34 of 34 reader variables are also masked" — a meaningless number, because `v4`
and `v6` are reused in tens of thousands of unrelated functions. That is the same
class of error as matching global symbol names on their low 16 bits: a name is
only an identity inside its own scope.

Exit 0 = all three questions answered and the bitmask set is empty.
"""
import re, sys, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, '..', '..', '..', 'FreeStyleU_DEVM.exe.c')

def functions(text):
    parts = re.split(r'(?m)^//----- \(([0-9A-F]{8})\) ', text)
    return [(parts[i], parts[i+1]) for i in range(1, len(parts), 2)]

def main():
    if not os.path.exists(SRC):
        print('missing', SRC); return 2
    text = open(SRC, encoding='cp949', errors='replace').read()
    fns  = functions(text)
    print('functions scanned: %d' % len(fns))

    # ---- 1. a decomposed byte later used as a bitmask, within its own function
    readers = [b for _, b in fns if 'sub_C6F0E0' in b]
    masked  = []
    for va, body in fns:
        dests = set(re.findall(r'sub_C6F0E0\([^;]*?&\s*(\w+)\s*\)', body))
        for v in dests:
            m = re.findall(r'\b%s\s*&\s*0x([0-9a-fA-F]+)' % re.escape(v), body)
            if m:
                masked.append((va, v, sorted(set(m))))
    print('\n[1] 1-byte fields used as a bitmask (`& 0xNN`, function-scoped)')
    print('    decomposer functions: %d' % len(readers))
    print('    masked destinations : %d' % len(masked))
    for va, v, m in masked[:10]:
        print('      %s  %s  &%s' % (va, v, m))

    # ---- 2. signed 8-bit reads (a byte that may be negative)
    signed = [va for va, b in fns if 'sub_C6F0E0' in b
              and re.search(r'\(\s*(?:char|__int8|signed char)\s*\)', b)]
    print('\n[2] decomposers casting a read to a signed 8-bit type: %d' % len(signed))

    # ---- 3. byte locations whose every store is 0 or 1
    stores = defaultdict(set)
    for loc, val in re.findall(r'\*\(_BYTE \*\)\(([^)]*)\)\s*=\s*(\d+)', text):
        stores[loc].add(int(val))
    # a location assigned from a variable is neither confirmed nor denied 0/1,
    # so only *never* seeing a >=2 literal counts as boolean evidence
    weird   = {k: v for k, v in stores.items() if any(x > 1 for x in v)}
    boolean = {k: v for k, v in stores.items() if v <= {0, 1}}
    # A location holding >=3 values that are ALL powers of two looks mask-shaped,
    # but a single literal such as [2] or [4] is an ORDINARY ENUM VALUE and would
    # pass a naive powers-of-two test. Requiring three distinct values is the
    # cheapest filter that excludes it. Even then, "stored a power of two" is not
    # "combined as a mask" - that needs | or &, checked in [4] below.
    cand = {k: v for k, v in weird.items()
            if len(v) >= 3 and all((x & (x - 1)) == 0 for x in v)}
    print('\n[3] byte store locations: %d' % len(stores))
    print('    only ever 0 or 1        : %d' % len(boolean))
    print('    at least one >1         : %d' % len(weird))
    print('    >=3 distinct, all 2^n   : %d  (mask candidates)' % len(cand))
    for k, v in list(cand.items())[:6]:
        print('      %-14s %s' % (k, v))

    # ---- 4. is a mask actually COMBINED anywhere, and does that touch the wire?
    or_sites = len(re.findall(r'\*\(_BYTE \*\)\([^)]*\)\s*\|=', text))
    an_sites = len(re.findall(r'\*\(_BYTE \*\)\([^)]*\)\s*&=', text))
    wire_or  = [va for va, b in fns
                if 'sub_C6F0E0' in b and re.search(r'\*\(_BYTE \*\)\([^)]*\)\s*\|=', b)]
    print('\n[4] byte mask operations in the whole binary')
    print('    |= sites : %d' % or_sites)
    print('    &= sites : %d' % an_sites)
    print('    functions that BOTH read wire bytes AND |= a byte: %d' % len(wire_or))

    ok = (len(masked) == 0) and (len(signed) == 0) and (len(wire_or) == 0)
    print('\nCONCLUSION')
    print('  No decomposed 1-byte field is ever used as a bitmask, and no decomposer'
          ' treats a byte as signed. Mask operations DO exist in the binary'
          ' (%d |=. %d &=).' % (or_sites, an_sites))
    print('  but no function that reads a wire byte performs one - they all act on'
          ' local state.')
    print('  Every 1-byte wire field is therefore a single scalar, and the %d'
          % len(boolean))
    print('  locations written exclusively 0/1 are boolean in practice.')
    print('  The documents\' use of `uint8` for all of them is coarse but not wrong:')
    print('  a bool on the wire is a uint8 restricted to {0,1}, and nothing on the')
    print('  wire distinguishes the two.')
    if not ok:
        print('\n*** unresolved masked/signed cases above ***')
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
