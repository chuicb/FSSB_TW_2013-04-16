"""Outbound composer census for the client's wire send surface.

Every outbound wire message is assembled through the composer entry
``sub_C6E600(code, len, buf)`` (literal message code as first argument) and
optionally queued with reliability through ``sub_C6E650(seq, code, handle)``
(code as second literal argument).  This generator scans every call site,
records its enclosing function definition and the length expression, and
produces the complete outbound inventory.

Output: docs/generated/outbound-lanes.tsv

Usage: python3 outbound_table.py [--check]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'FreeStyleU_DEVM.exe.c'
OUTPUT = ROOT / 'docs' / 'generated' / 'outbound-lanes.tsv'

DEF_RE = re.compile(r'^//----- \(00([0-9A-Fa-f]+)\)')
# sub_C6E600(<code>, <len>, <buf>) — code is always a literal at the call sites
COMPOSE_RE = re.compile(r'sub_C6E600\((\d+), ([^,]+),')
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


def main() -> int:
    data = rows()
    text = render(data)
    codes = sorted({c for _, _, c, _, _ in data})
    if '--check' in sys.argv:
        if not OUTPUT.exists():
            print(f'outbound_table: {OUTPUT} missing', file=sys.stderr)
            return 1
        if OUTPUT.read_text(encoding='utf-8') != text:
            print('outbound_table: drift between FreeStyleU_DEVM.exe.c '
                  f'and {OUTPUT}; rerun without --check', file=sys.stderr)
            return 1
        print(f'outbound_table: {len(data)} sites, {len(codes)} codes -- '
              'up to date')
        return 0
    OUTPUT.write_text(text, encoding='utf-8')
    print(f'outbound_table: wrote {len(data)} sites, {len(codes)} codes '
          f'-> {OUTPUT.relative_to(ROOT)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
