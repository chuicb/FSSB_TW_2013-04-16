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

Queue-pull pumps (PULL_EXTRA) are the second pump architecture: the pump
signature is ``(this, <arg>)`` and it dequeues wire messages itself via
``sub_C6E6A0(&code, &len, buf)`` before routing on the code.  Their case
arms route three ways: a direct ``sub_...`` handler, a ``goto LABEL_n``
shared tail, or drop.  Shared-tail actions are grounded in the label body
itself (LABEL_133 = nested ``vf44(this+12) -> vf44(62) -> vf172`` delegate,
LABEL_96 = ``sub_A70070``, LABEL_171 = loop-continue = drop) and pinned by
test_packet.py.  Singleton compare arms (``== N`` with an immediate action)
are rows too; compound/range compare arms are documented verbatim in
docs/peer.md §17 instead of being guessed into rows.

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

# queue-pull pumps: (layer, fn, def-line-1based, code var, body var)
PULL_EXTRA = [
    ('VSLogic', 'sub_A60CD0', 850040, 'v8', 'Src'),
]
# shared-tail label -> route token (label bodies pinned in test_packet.py)
PULL_LABELS = {
    'LABEL_133': 'delegate#62.vf172',
    'LABEL_96': 'sub_A70070',
    'LABEL_171': 'drop',
}
CASE_ANY_RE = re.compile(r'case (0x[0-9A-Fa-f]+u?|\d+u?):')
GOTO_RE = re.compile(r'goto (LABEL_\d+)')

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


def pump_entries(lines: list[str], start: int, end: int,
                 subj: str, buf: str) -> list[tuple[int, str, str]]:
    """One row per routed code of a queue-pull pump (VSLogic sub_A60CD0).

    Case labels (decimal or hex, optional ``u`` suffix) fall through to a
    shared arm; every label of the group shares the arm action.  Singleton
    ``== N`` compare arms with an immediate call/goto action are rows too;
    compound (|| / &&) and range conditions are deliberately left to the
    verbatim table in docs/peer.md §17.  Handler tokens: first ``sub_`` call
    in the arm, else the PULL_LABELS resolution of the arm's goto, else
    ``drop`` when the arm ends the loop (no action).
    """
    rows: list[tuple[int, str, str]] = []

    def action_of(arm: list[str]) -> str:
        for ln in arm:
            m = re.search(r'\b(sub_[0-9A-Fa-f]{5,8})\(', ln)
            if m:
                return m.group(1)
        for ln in arm:
            m = GOTO_RE.search(ln)
            if m:
                return PULL_LABELS[m.group(1)]
        return 'drop'

    codes: list[tuple[int, str]] = []   # (line, code-decimal)
    arm: list[str] = []
    switch_on = ''

    def flush() -> None:
        nonlocal codes, arm
        if codes:
            act = action_of(arm)
            for ln, code in codes:
                rows.append((ln, code, act))
        codes = []
        arm = []

    act_re = re.compile(r'\b(goto LABEL_\w+|sub_[0-9A-Fa-f]{5,8}\(|return\b)')
    for i in range(start, end):
        line = lines[i]
        if line.strip().startswith('switch ('):
            switch_on = line
        m = CASE_ANY_RE.search(line) if subj in switch_on else None
        if m:
            codes.append((i, str(int(m.group(1).rstrip('u'), 0))))
            continue
        cm = re.search(re.escape(subj) + r' == (\d+)', line)
        if cm and '||' not in line and '&&' not in line:
            after = line[cm.end():]
            act = ''
            am = re.search(r'\) ?(goto LABEL_\w+|sub_[0-9A-Fa-f]{5,8}\()', after)
            if am:
                act = am.group(1)
            elif after.rstrip().endswith(')') and i + 1 < end:
                nxt = lines[i + 1].strip()
                if nxt == '{' and i + 2 < end:
                    nxt = lines[i + 2].strip()
                nm = re.match(r'(goto LABEL_\w+|sub_[0-9A-Fa-f]{5,8}\()', nxt)
                if nm and not nxt.startswith(('||', '&&')):
                    act = nm.group(1)
            if act:
                codes.append((i, cm.group(1)))
                arm = [act]
                flush()
                continue
        if codes:
            am = act_re.search(line)
            if am and line.strip() != 'return result;':
                arm = [line]
                flush()
            elif line.strip() in ('break;', 'return;'):
                flush()
    flush()
    return rows


def build() -> str:
    lines = [''] + SOURCE.read_text(encoding='utf-8', errors='replace').split('\n')
    rows = ['layer\tfunction\tline\tcode\thandler']
    pumps = {(fn) for _l, fn, _s, _v, _b in PULL_EXTRA}
    found: list[tuple[str, str, int, str, str]] = discover(lines)
    for layer, fn, start, subj, buf in PULL_EXTRA:
        found.append((layer, fn, start, subj, buf))
    found.sort(key=lambda t: t[2])
    for cls, fn, start, subject, buf in found:
        s, e = body_range(lines, start)
        if fn in pumps:
            got = pump_entries(lines, s, e, subject, buf)
        else:
            got = entries(lines, s, e, subject, buf)
        for line, code, handler in got:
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
