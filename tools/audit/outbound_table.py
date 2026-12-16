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

DEF_RE = re.compile(r'^//----- \(00([0-9A-Fa-f]+)\)')
# sub_C6E600(<code>, <len>, <buf>) — code is always a literal at the call sites
COMPOSE_RE = re.compile(r'sub_C6E600\((\d+), ([^,]+), ([^)]+)\)')
# sub_C6E650(<seq>, <code>, ...) — code is the second literal argument
RELIABLE_RE = re.compile(r'sub_C6E650\((\d+), (\d+),')


def rows() -> list[tuple[int, str, int, str, str]]:
    lines = SOURCE.read_text(encoding='utf-8', errors='replace').splitlines()
    out: list[tuple[int, str, int, str, str]] = []
    fn = ''
    for i, text in enumerate(lines, 1):
        m = DEF_RE.match(text)
        if m:
            fn = 'sub_' + m.group(1).upper()
            continue
        for kind, rx in (('compose', COMPOSE_RE), ('reliable', RELIABLE_RE)):
            m = rx.search(text)
            if m:
                if kind == 'compose':
                    code, length = int(m.group(1)), m.group(2).strip()
                else:
                    code, length = int(m.group(2)), '(reliable)'
                out.append((i, fn, code, length, kind))
                break
    return out


def render(data: list[tuple[int, str, int, str, str]]) -> str:
    out = ['line\tfunction\tcode\tlength_expr\tkind']
    out += [f'{n}\t{fn}\t{code}\t{length}\t{kind}'
            for n, fn, code, length, kind in data]
    return '\n'.join(out) + '\n'


DECL_RE = re.compile(r'^(?:int|char|_BYTE|_DWORD|void|size_t|unsigned|float|bool)\b')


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
        for j in range(n - 1, max(0, n - 40), -1):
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


def main() -> int:
    data = rows()
    text = render(data)
    fill_text = fills(data)
    codes = sorted({c for _, _, c, _, _ in data})
    if '--check' in sys.argv:
        for path, want in ((OUTPUT, text), (FILLS, fill_text)):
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
    print(f'outbound_table: wrote {len(data)} sites, {len(codes)} codes '
          f'-> {OUTPUT.relative_to(ROOT)} + {FILLS.name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
