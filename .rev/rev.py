#!/usr/bin/env python3
"""Reverse-engineering helper for FreeStyleU_DEVM.exe.c
  idx                 build .rev/idx.pkl (function index)
  fn <addr>...        print function bodies
  find <regex>        search function signatures
  grep <regex> [ctx]  grep the .c with line numbers + enclosing function
  dis <va> [len]      capstone disassembly of the PE at VA
  xref <va>           find references to a VA (sub_ name / hex literal)
"""
import pickle, re, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CFILE = ROOT + "/FreeStyleU_DEVM.exe.c"
PE = ROOT + "/FreeStyleU_DEVM.exe"
IDX = ROOT + "/.rev/idx.pkl"

def build():
    hdr = re.compile(r"^//----- \(([0-9A-F]{8})\) -+")
    funcs = []
    sig = None
    L = open(CFILE, encoding="utf-8", errors="replace").readlines()
    with open(CFILE, encoding="utf-8", errors="replace") as f:
        for i, l in enumerate(f, 1):
            if l.startswith("// SIG:"):
                sig = l[7:].strip()
            m = hdr.match(l)
            if m:
                funcs.append([m.group(1), i, 0, sig or ""])
                pending_sig = len(funcs) - 1
    for k in range(len(funcs) - 1):
        funcs[k][2] = funcs[k + 1][1] - 1
    funcs[-1][2] = 1898268
    # fill in signatures from the first non-comment line of each function
    for k, f in enumerate(funcs):
        if f[3]:
            continue
        for j in range(f[1], min(f[1] + 6, f[2])):
            t = L[j].strip()
            if t and not t.startswith("//") and t != "{":
                f[3] = t
                break
    pickle.dump(funcs, open(IDX, "wb"))
    print(len(funcs), "functions")
    return funcs

def load():
    if not os.path.exists(IDX):
        return build()
    return pickle.load(open(IDX, "rb"))

def lines():
    return open(CFILE, encoding="utf-8", errors="replace").readlines()

def fnmap(funcs):
    return {a: (s, e, n) for a, s, e, n in funcs}

def enclosing(fm, ln):
    lo, hi = 0, len(fm) - 1
    arr = sorted(fm.items(), key=lambda kv: kv[1][0])
    import bisect
    starts = [kv[1][0] for kv in arr]
    k = bisect.bisect_right(starts, ln) - 1
    if k < 0:
        return "?"
    return arr[k][0]

def main():
    cmd = sys.argv[1]
    if cmd == "idx":
        build(); return
    funcs = load(); fm = fnmap(funcs)
    L = lines()
    if cmd == "fn":
        for a in sys.argv[2:]:
            a = a.upper().lstrip("0").rjust(8, "0")
            if a not in fm:
                print(a, "not found"); continue
            s, e, sig = fm[a]
            print(f"===== {a}  lines {s}-{e} =====")
            print("// SIG:", sig)
            for i in range(s - 1, min(e, s + 4000)):
                print(f"{i+1}: {L[i]}", end="")
            print()
    elif cmd == "find":
        rx = re.compile(sys.argv[2], re.I)
        for a, s, e, n in funcs:
            if rx.search(n):
                print(a, n[:160])
    elif cmd == "grep":
        rx = re.compile(sys.argv[2])
        ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        arr = sorted(fm.items(), key=lambda kv: kv[1][0])
        import bisect
        starts = [kv[1][0] for kv in arr]
        n = 0
        for i, l in enumerate(L, 1):
            if rx.search(l):
                k = bisect.bisect_right(starts, i) - 1
                f = arr[k][0] if k >= 0 else "?"
                print(f"{i}: [{f}] {l.rstrip()[:220]}")
                for j in range(max(0, i - 1 - ctx), min(len(L), i + ctx)):
                    if j != i - 1:
                        print(f"    {j+1}: {L[j].rstrip()[:220]}")
                n += 1
                if n > 400:
                    print("... (truncated)"); break
    elif cmd == "dis":
        import pefile
        from capstone import Cs, CS_ARCH_X86, CS_MODE_32
        pe = pefile.PE(PE, fast_load=True)
        base = pe.OPTIONAL_HEADER.ImageBase
        va = int(sys.argv[2], 16)
        ln = int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x100
        off = pe.get_offset_from_rva(va - base)
        data = pe.get_data(va - base, ln)
        md = Cs(CS_ARCH_X86, CS_MODE_32)
        for i in md.disasm(data, va):
            print(f"{i.address:08X}  {i.mnemonic:8s} {i.op_str}")
    elif cmd == "xref":
        va = int(sys.argv[2], 16)
        name = "sub_%X" % va
        rx = re.compile(re.escape(name) + r"\b|%08X|%X\b" % (va, va), re.I)
        for i, l in enumerate(L, 1):
            if rx.search(l):
                print(f"{i}: {l.rstrip()[:200]}")
    else:
        print(__doc__)

if __name__ == "__main__":
    main()
