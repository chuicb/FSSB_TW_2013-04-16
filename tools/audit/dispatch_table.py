"""Message-dispatch layer tables for the CInterfaceLayer/CLogicLayer message
pumps (Lobby / Room / VSLobby / TournamentMatchList / Mission / GamePlayGround
and the remaining UI layers).

Every UI/logic layer receives wire messages through a dispatcher with the
signature ``(this, __int16 a2, int *<buf>, __int16 a4)`` where ``a2`` is the
message code and ``<buf>`` carries the decoded payload (parameter name varies:
``a3``, ``Src``, …).  GamePlayGround::sub_982800 is a sub-code processor: it
dispatches on ``v26``, the sub-code carried inside the buffer.

This generator auto-discovers every dispatcher definition, then extracts the
top-level message-code branches:

* ``a2 == N``            — comparison-tree entries (a2 is never reassigned)
* ``case N:`` under ``switch ( <subject> )`` — switch-table entries (nested
  switches on other subjects are excluded by tracking the switch subject)

Each entry records the first ``<buf>``-taking call seen in its branch (the
ingest feeder) when present, else the last call in the branch.

Output: docs/generated/dispatch-layers.tsv

Usage: python3 dispatch_table.py [--check]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'FreeStyleU_DEVM.exe.c'
OUTPUT = ROOT / 'docs' / 'generated' / 'dispatch-layers.tsv'

# auto-discovered dispatchers: ``ret __thiscall Class::sub_XXX(this, __int16
# a2, int *BUF, (unsigned )?__int16 a4)`` definitions (no trailing semicolon)
DEF_RE = re.compile(
    r'^\w[\w \*]*__thiscall (C[A-Za-z0-9_]+::)?(sub_[0-9A-Fa-f]+)\('
    r'[^)]*, (?:unsigned )?__int16 a2, int \*(\w+), (?:unsigned )?__int16 a4\)$'
)
# manual extras with different signatures
EXTRA = [
    ('CLogicLayer_GamePlayGround', 'sub_982800', 747685, 'v26', 'a3'),
]

ENTRY_RE = re.compile(r'a2 == (\d+)')
CASE_RE = re.compile(r'case (\d+):')
SWITCH_RE = re.compile(r'switch \(([^)]*)\)')
CALL_RE = re.compile(r'\b(sub_[0-9A-Fa-f]{5,8})\(')
TOP_DEF_RE = re.compile(r'^[_a-zA-Z].*\(')


def discover(lines: list[str]) -> list[tuple[str, str, int, str, str]]:
    out = []
    for i, line in enumerate(lines):
        m = DEF_RE.match(line)
        if m:
            cls = (m.group(1) or 'free_')[:-2] if m.group(1) else 'free_fn'
            out.append((cls, m.group(2), i, 'a2', m.group(3)))
    for cls, fn, start, subject, buf in EXTRA:
        out.append((cls, fn, start, subject, buf))
    out.sort(key=lambda t: t[2])
    return out


def body_range(lines: list[str], start: int) -> tuple[int, int]:
    end = start + 1
    while end < len(lines) and not (TOP_DEF_RE.match(lines[end]) and not lines[end].startswith(' ')):
        end += 1
    return start, end


def entries(lines: list[str], start: int, end: int, subject: str, buf: str):
    out: list[tuple[int, str, str]] = []
    switch_subject = ''
    pending: tuple[int, str] | None = None
    calls: list[tuple[str, bool]] = []

    def flush() -> None:
        nonlocal pending, calls
        if pending is None:
            return
        handler = ''
        for name, takes_buf in calls:
            if takes_buf:
                handler = name
                break
        if not handler and calls:
            handler = calls[-1][0]
        out.append((pending[0], pending[1], handler))
        pending = None
        calls = []

    for i in range(start, end):
        line = lines[i]
        m = SWITCH_RE.search(line)
        if m:
            switch_subject = m.group(1).strip()
        code = None
        em = ENTRY_RE.search(line) if subject == 'a2' else None
        if em:
            code = em.group(1)
        else:
            cm = CASE_RE.search(line)
            if cm and switch_subject == subject:
                code = cm.group(1)
        if code is not None:
            flush()
            pending = (i, code)
        elif pending is not None:
            if line.strip() in ('break;', 'return;'):
                flush()
                continue
            for call in CALL_RE.finditer(line):
                args = line[call.end():].split(';', 1)[0]
                calls.append((call.group(1), buf in args))
    flush()
    return out


def build() -> str:
    lines = [''] + SOURCE.read_text(encoding='utf-8', errors='replace').split('\n')
    rows = ['layer\tfunction\tline\tcode\thandler']
    for cls, fn, start, subject, buf in discover(lines):
        s, e = body_range(lines, start)
        for line, code, handler in entries(lines, s, e, subject, buf):
            rows.append(f'{cls}\t{fn}\t{line}\t{code}\t{handler}')
    return '\n'.join(rows) + '\n'


def main() -> int:
    want = build()
    if '--check' in sys.argv:
        have = OUTPUT.read_text(encoding='utf-8') if OUTPUT.exists() else ''
        if have != want:
            print('dispatch-layers.tsv is stale — run dispatch_table.py')
            return 1
        print(f'dispatch-layers.tsv up to date ({want.count(chr(10)) - 1} rows)')
        return 0
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(want, encoding='utf-8')
    print(f'wrote {OUTPUT} ({want.count(chr(10)) - 1} rows)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
