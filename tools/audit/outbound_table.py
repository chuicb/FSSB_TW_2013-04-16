"""Outbound composer census for the client's wire send surface.

Every outbound wire message is assembled through the composer entry
``sub_C6E600(code, len, buf)`` (literal message code as first argument) and
optionally queued with reliability through ``sub_C6E650(seq, code, handle)``
(code as second literal argument).  This generator scans every call site,
records its enclosing function definition and the length expression, and
produces the complete outbound inventory.

Output: docs/generated/outbound-lanes.tsv (site census) and
docs/generated/outbound-fills.tsv (per-site buffer-fill shape hints: the
statements that fill the compose buffer before each send, normalised).

Usage: python3 outbound_table.py [--check]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'FreeStyleU_DEVM.exe.c'
OUTPUT = ROOT / 'docs' / 'generated' / 'outbound-lanes.tsv'
FILLS = ROOT / 'docs' / 'generated' / 'outbound-fills.tsv'
BODIES = ROOT / 'docs' / 'generated' / 'outbound-bodies.tsv'

DEF_RE = re.compile(r'^//----- \(00([0-9A-Fa-f]+)\)')
# sub_C6E600(<code>, <len>, <buf>) — code is a literal at ordinary call sites
COMPOSE_RE = re.compile(r'sub_C6E600\((\d+), ([^,]+), ([^)]+)\)')
# sub_C6E600(<var>, …) — dynamic send path (code carried in the buffer head)
DYNAMIC_RE = re.compile(r'sub_C6E600\((\w+), ')
# sub_C6E650(<seq>, <code>, ...) — code is the second literal argument
RELIABLE_RE = re.compile(r'sub_C6E650\((\d+), (\d+),')
# forwarder helpers: sub_647D60/sub_836BF0(<literal code>, <buf>) wrap C6E600
FORWARD_RE = re.compile(r'sub_(?:647D60|836BF0)\((\d+),')


def rows() -> list[tuple[int, str, int, str, str]]:
    lines = SOURCE.read_text(encoding='utf-8', errors='replace').splitlines()
    out: list[tuple[int, str, int, str, str]] = []
    fn = ''
    for i, text in enumerate(lines, 1):
        m = DEF_RE.match(text)
        if m:
            fn = 'sub_' + m.group(1).upper()
            continue
        for kind, rx in (('compose', COMPOSE_RE), ('reliable', RELIABLE_RE),
                         ('forward', FORWARD_RE)):
            m = rx.search(text)
            if m:
                if kind == 'compose':
                    code, length = int(m.group(1)), m.group(2).strip()
                elif kind == 'reliable':
                    code, length = int(m.group(2)), '(reliable)'
                else:
                    code, length = int(m.group(1)), '(forward)'
                out.append((i, fn, code, length, kind))
                break
        else:
            m = DYNAMIC_RE.search(text)
            if m and 'sub_C6E600(' in text:
                out.append((i, fn, -1, '(dynamic:' + m.group(1) + ')',
                            'dynamic'))
    return out


def render(data: list[tuple[int, str, int, str, str]]) -> str:
    out = ['line\tfunction\tcode\tlength_expr\tkind']
    out += [f'{n}\t{fn}\t{code}\t{length}\t{kind}'
            for n, fn, code, length, kind in data]
    return '\n'.join(out) + '\n'


DECL_RE = re.compile(r'^(?:int|char|_BYTE|_DWORD|void|size_t|unsigned|float|'
                     r'bool|__int16|_WORD|short|BYTE|__int64|_QWORD)\b')


def fills(data: list[tuple[int, str, int, str, str]]) -> str:
    """Per-site buffer-fill shape hints (statements mentioning the compose
    buffer above each send, most-recent first, truncated)."""
    lines = SOURCE.read_text(encoding='utf-8', errors='replace').splitlines()
    out = ['line\tcode\tbuf\tfill_shape\tfills']
    for n, _fn, code, length, kind in data:
        if kind != 'compose':
            continue
        m = COMPOSE_RE.search(lines[n - 1])
        buf = m.group(3).strip() if m else ''
        bufname = buf.lstrip('&')
        stmts: list[str] = []
        lo = max(0, n - 300)
        for j in range(n - 1, lo, -1):
            if DEF_RE.match(lines[j - 1]):
                lo = j
                break
        for j in range(n - 1, lo, -1):
            s = lines[j - 1].strip()
            if bufname and re.search(r'\b' + re.escape(bufname) + r'\b', s):
                if DECL_RE.match(s):
                    break
                if 'sub_C6E600(' not in s:
                    stmts.append(re.sub(r'\s+', ' ', s)[:140])
            if len(stmts) >= 6:
                break
        shape = 'empty' if length == '0' else (
            'const-store' if len(stmts) == 1 and re.match(
                re.escape(bufname) + r' = -?\w+;$', stmts[0]) else
            'field-store' if len(stmts) == 1 else
            'multi' if stmts else 'unseen')
        out.append(f'{n}\t{code}\t{buf}\t{shape}\t{" ⏐ ".join(reversed(stmts))}')
    return '\n'.join(out) + '\n'


TYPE_SIZE = {'int': 4, '_DWORD': 4, 'float': 4, '__int16': 2, '_WORD': 2,
             'short': 2, 'char': 1, '_BYTE': 1, 'bool': 1, 'BYTE': 1}
CONST_RE = re.compile(r'^(\w+) = (-?\w+);$')
FIELD_RE = re.compile(
    r'^(\w+) = \*\((?:unsigned )?(\w+) \*\)\((?:this|\w+) \+ (\d+)\)')
DECL_ANY = re.compile(r'\b(?:int|char|_BYTE|_DWORD|void|size_t|unsigned|float|'
                      r'bool|__int16|_WORD|short|BYTE)\s+\*?(\w+)\s*[;[]')
MEMCPY_RE = re.compile(r'^memcpy\((\w+), (\w+) \+ (\d+), sizeof\(\1\)\);$')
MEMCPY_SRC_RE = re.compile(r'^memcpy\((\w+), (\w+), sizeof\(\1\)\);$')
CURSOR_RE = re.compile(r'^(\w+) = \(bool \*\)&(\w+);$')
ARRAY_RE = re.compile(r'^(\w+)\[(\d+)\] = (.+);$')
VARCOPY_RE = re.compile(r'^(\w+) = (\w+);$')
CHAIN_DW_RE = re.compile(r'^\*\(_DWORD \*\)&(\w+)\[(\d+)\] = (.+);$')
CHAIN_DW0_RE = re.compile(r'^\*\(_DWORD \*\)(\w+) = (.+);$')
CHAIN_W0_RE = re.compile(r'^\*\(_WORD \*\)(\w+) = (.+);$')
CHAIN_W_RE = re.compile(r'^\*\(_WORD \*\)&(\w+)\[(\d+)\] = (.+);$')
CHAIN_CP_RE = re.compile(r'^memcpy\(&(\w+)\[(\d+)\], [^,]+, (0x[0-9A-Fa-f]+u?|\d+u?)\);$')
CHAIN_CP0_RE = re.compile(r'^memcpy\((\w+), [^,]+, (0x[0-9A-Fa-f]+u?|\d+u?)\);$')
BYTE_DECL_RE = re.compile(r'\b(?:_BYTE|char|BYTE)\s+(\w+)\s*\[')
INT_DECL_RE = re.compile(r'\b(?:_DWORD|int|DWORD|__int32)\s+(\w+)\s*\[')
ANY_ARR_RE = re.compile(
    r'\b(\w+)\s+(\w+)\s*\[\s*(\d+)\s*\]')
ARR_TYPE_SIZE = {'_BYTE': 1, 'char': 1, 'BYTE': 1,
                 '__int16': 2, '_WORD': 2, 'short': 2, 'WORD': 2,
                 '_DWORD': 4, 'int': 4, 'DWORD': 4, '__int32': 4, 'float': 4}


def _elem_size(lines: list[str], n: int, name: str) -> int:
    """Element size of an array buffer (1/2/4), 0 if unknown."""
    lo = max(0, n - 400)
    for j in range(n - 1, lo, -1):
        if DEF_RE.match(lines[j - 1]):
            lo = j
            break
    for j in range(n - 1, lo, -1):
        m = ANY_ARR_RE.search(lines[j - 1])
        if m and m.group(2) == name:
            return ARR_TYPE_SIZE.get(m.group(1), 0)
        if DECL_ANY.search(lines[j - 1]) and re.search(
                r'\b' + re.escape(name) + r'\s*;', lines[j - 1]):
            return 0
    return 0


def _is_byte_array(lines: list[str], n: int, name: str) -> bool:
    for j in range(n - 1, max(0, n - 300), -1):
        m = BYTE_DECL_RE.search(lines[j - 1])
        if m:
            if m.group(1) == name:
                return True
            continue
        if DECL_ANY.search(lines[j - 1]) and re.search(
                r'\b' + re.escape(name) + r'\s*[;[]', lines[j - 1]):
            return False
    return False


def _is_int_array(lines: list[str], n: int, name: str) -> bool:
    for j in range(n - 1, max(0, n - 300), -1):
        m = INT_DECL_RE.search(lines[j - 1])
        if m:
            if m.group(1) == name:
                return True
            continue
        if (BYTE_DECL_RE.search(lines[j - 1]) or DECL_ANY.search(lines[j - 1])) \
                and re.search(r'\b' + re.escape(name) + r'\s*[;[]', lines[j - 1]):
            return False
    return False


def _decl_size(lines: list[str], n: int, name: str) -> int | None:
    lo = max(0, n - 400)
    for j in range(n - 1, lo, -1):
        if DEF_RE.match(lines[j - 1]):
            lo = j
            break
    for j in range(n - 1, lo, -1):
        d = DECL_ANY.search(lines[j - 1])
        if d and d.group(1) == name:
            m = re.search(r'(\w+)\s+' + re.escape(name) + r'\s*[;[]', lines[j - 1])
            if m:
                typ = m.group(1)
                if typ in TYPE_SIZE:
                    return TYPE_SIZE[typ]
                m2 = re.search(re.escape(name) + r'\s*\[(\d+)\]', lines[j - 1])
                if m2 and typ in TYPE_SIZE:
                    return TYPE_SIZE[typ] * int(m2.group(1))
            return None
    return None


def bodies(fills_text: str, lengths: dict[int, str] | None = None) -> str:
    """Definitive body specs for compose sites.  Sizes come from the deref
    type (field-store), the local declaration, array slot order, cursor
    aliases, or mixed-chain offsets.  Sites no rule covers fall back to a
    len-formula spec (the composer's length expression is the exact size
    semantics)."""
    if lengths is None:
        lengths = {n: length for n, _fn, _c, length, kind in rows()
                   if kind == 'compose'}
    lines = SOURCE.read_text(encoding='utf-8', errors='replace').splitlines()
    out = ['line\tcode\tsize\tspec']
    for row in fills_text.splitlines()[1:]:
        line_s, code, _buf, shape, stmts = row.split('\t', 4)
        if shape == 'empty':
            out.append(f'{line_s}\t{code}\t0\tempty')
            continue
        if shape not in ('const-store', 'field-store', 'multi'):
            continue
        n = int(line_s)
        stmt = stmts.split(' ⏐ ')[0]
        m = CONST_RE.match(stmt) if shape == 'const-store' else None
        if m:
            name, value = m.groups()
            size = _decl_size(lines, n, name)
            if size:
                kind = 'const' if re.match(r'-?\w+$', value) and value.lstrip(
                    '-').isdigit() else 'value'
                out.append(f'{n}\t{code}\t{size * 8}\t{kind} {value}')
                continue
        m = FIELD_RE.match(stmt) if shape != 'multi' else None
        if m:
            name, typ, off = m.groups()
            size = TYPE_SIZE.get(typ)
            if size:
                out.append(f'{n}\t{code}\t{size * 8}\tthis+{off}')
                continue
        m = VARCOPY_RE.match(stmt) if shape != 'multi' else None
        if m and m.group(1) != m.group(2):
            size = _decl_size(lines, n, m.group(1))
            if size:
                out.append(f'{n}\t{code}\t{size * 8}\tvalue {m.group(2)}')
                continue
        m = (MEMCPY_RE.match(stmt) or MEMCPY_SRC_RE.match(stmt)
             ) if shape != 'multi' else None
        if m:
            name = m.group(1)
            size = _decl_size(lines, n, name)
            if size:
                if MEMCPY_RE.match(stmt):
                    out.append(f'{n}\t{code}\t{size * 8}\tblock this+{m.group(3)}')
                else:
                    out.append(f'{n}\t{code}\t{size * 8}\tblock {m.group(2)}')
                continue
        stmts_all = stmts.split(' ⏐ ')
        m = CURSOR_RE.match(stmts_all[0]) if stmts_all else None
        if m and len(stmts_all) == 2:
            _alias, base = m.groups()
            m2 = re.match(re.escape(base) + r' = (.+);$', stmts_all[1])
            if m2:
                out.append(f'{n}\t{code}\t32\tvalue {m2.group(1)}')
                continue
        arr = [ARRAY_RE.match(s) for s in stmts_all]
        if arr and all(arr) and len({a.group(1) for a in arr}) == 1:
            idxs = [int(a.group(2)) for a in arr]
            if idxs == list(range(len(idxs))):
                exprs = ','.join(a.group(3)[:40] for a in arr)
                out.append(f'{n}\t{code}\t{32 * len(arr)}\tarr[{len(arr)}]: {exprs}')
                continue
        # mixed chain: dword/word stores + literal-size memcpys; offsets
        # resolved through the buffer's element size (byte array = direct,
        # int array = 4*idx)
        ops: list[tuple[int, int, str]] = []
        ok = bool(stmts_all)
        base = None
        for s in stmts_all:
            m = CHAIN_DW_RE.match(s)
            if m:
                ops.append((int(m.group(2)), 4, 'dw'))
                base = base or m.group(1)
                continue
            m = CHAIN_DW0_RE.match(s)
            if m:
                ops.append((0, 4, 'dw'))
                base = base or m.group(1)
                continue
            m = CHAIN_W0_RE.match(s)
            if m:
                ops.append((0, 2, 'w'))
                base = base or m.group(1)
                continue
            m = CHAIN_W_RE.match(s)
            if m:
                ops.append((int(m.group(2)), 2, 'w'))
                base = base or m.group(1)
                continue
            m = CHAIN_CP0_RE.match(s)
            if m:
                sz = int(m.group(2).rstrip('u'), 0)
                ops.append((0, sz, 'cp'))
                base = base or m.group(1)
                continue
            m = CHAIN_CP_RE.match(s)
            if m:
                sz = int(m.group(3).rstrip('u'), 0)
                ops.append((int(m.group(2)), sz, 'cp'))
                base = base or m.group(1)
                continue
            m = ARRAY_RE.match(s)
            if m:
                ops.append((int(m.group(2)), 4, 'dw'))
                base = base or m.group(1)
                continue
            ok = False
            break
        if ok and base:
            elem = _elem_size(lines, n, base)
            if elem:
                resolved = [(off * elem, sz, k) for off, sz, k in ops]
                resolved.sort()
                total = resolved[-1][0] + resolved[-1][1]
                desc = '; '.join(f'{k}{sz}@{off}' for off, sz, k in resolved)
                out.append(f'{n}\t{code}\t{total * 8}\tchain: {desc}')
                continue
        out.append(f'{n}\t{code}\t0\tlen-formula: {lengths.get(n, "?")}')
    return '\n'.join(out) + '\n'


def main() -> int:
    data = rows()
    text = render(data)
    fill_text = fills(data)
    body_text = bodies(fill_text)
    codes = sorted({c for _, _, c, _, _ in data if c > 0})
    if '--check' in sys.argv:
        for path, want in ((OUTPUT, text), (FILLS, fill_text),
                           (BODIES, body_text)):
            if not path.exists():
                print(f'outbound_table: {path} missing', file=sys.stderr)
                return 1
            if path.read_text(encoding='utf-8') != want:
                print('outbound_table: drift between FreeStyleU_DEVM.exe.c '
                      f'and {path}; rerun without --check', file=sys.stderr)
                return 1
        print(f'outbound_table: {len(data)} sites, {len(codes)} codes -- '
              'up to date')
        return 0
    OUTPUT.write_text(text, encoding='utf-8')
    FILLS.write_text(fill_text, encoding='utf-8')
    BODIES.write_text(body_text, encoding='utf-8')
    print(f'outbound_table: wrote {len(data)} sites, {len(codes)} codes '
          f'-> {OUTPUT.relative_to(ROOT)} + {FILLS.name} + {BODIES.name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
