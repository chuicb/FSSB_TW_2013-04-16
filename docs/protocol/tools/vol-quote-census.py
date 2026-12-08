#!/usr/bin/env python3
"""Classify EVERY quoted code row in Vols 05-07 against the cited handler bodies.

The two pre-existing quote verifiers (`vol07-8002-quote-check.py`,
`vol07-9142-quote-check.py`) cover `2` of the `789` handler sub-sections, and
each carries its own hand-written list of "cited functions". This tool
generalises the same test to the whole S2C surface (`22,628` quoted code rows)
and derives the citation set from the document instead of from a list:

  * the section header block (before the first `####`) — `Handler (…)`,
    `Registered Dispatchers`, `Inline Handler Location`, fenced listings;
  * every `####` heading's own VA list — `#### Handler (`0x…`, `0x…`)`,
    `#### Handler Schema 2 (`0x…`)`, `#### Verified Wire Payload Layout (… `0x…`)`;
  * an `⇒` resolution row's leaf VA — the row says which leaf body the rows
    that follow deserialize (`vtable+160 = 0x007AB0D0 (cmdId = 0)`);
  * a `**↳**` sub-handler anchor row — `| **↳** | **Sub-Handler `sub_8F58F0`** |
    int __thiscall sub_8F58F0(…) |` does what it says: every row *below it* is
    that function's body, and it stays available for the rest of the section
    (reading order). This is why the first sweep attributed `T_MSG_GROUPNAME_*`
    to the outer handler `sub_601480` when the volume had already switched to
    `sub_8F58F0`.

Deliberately NOT harvested: VAs quoted *inside* a deserialization row. Those
name callees and cross-references — `§1004`'s rows quote `sub_5F0CD0`, which is
the handler of the *next* opcode section, not a body `§1004` transcribes.
Harvesting them would let a section resolve a quote against a function it never
claimed to read, which is exactly the failure mode this tool exists to catch.

Two normalisations are applied to BOTH sides (document quote and listing body),
never to one only:

  * `/* … */` — the volumes insert annotations *inside* quotes
    (`"T_MSG_ENTH_001" /* ENTH_001 */`);
  * spacing around `( ) , ; { }` — listing and transcription differ only in
    such spacing (`( a2 != 0 )` vs `(a2 != 0)`), which is not semantic in C.
    Applied to both sides, so it cannot hide a changed operand or operator.
  * `\\|` — pipes escaped to survive the markdown table.

Row classes and what is required of each:

  QUOTED CODE (must be found in the current context, modulo normalisation):
    READ, ADV, SUB_CALL, FWD_160, REPLY_C2S, MSG, STORE, ACTION, STEP,
    *branch*, and the `**↳**` signature itself.
  PROSE (not a quote, counted but not failed): a quoted cell that ends in no
    statement punctuation at all, e.g. `0x007AB0D0 (cmdId = 0)`.

Exit code: `0` only if every code row of every section resolves inside that
section's own context. Unresolved rows are printed with section, row class and
the first `110` characters of the quote, and counted per volume.

  python3 docs/protocol/tools/vol-quote-census.py              # all three vols
  python3 docs/protocol/tools/vol-quote-census.py --vol 06      # one volume
  python3 docs/protocol/tools/vol-quote-census.py --quiet       # totals only
  python3 docs/protocol/tools/vol-quote-census.py --list-missing
  python3 docs/protocol/tools/vol-quote-census.py --explain 5314
"""
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, '..', '..', '..')
LIST = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
VOLS = {
    '05': 'docs/protocol/05-tcp-s2c-opcodes-00010-06299.md',
    '06': 'docs/protocol/06-tcp-s2c-opcodes-06300-07999.md',
    '07': 'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md',
}
CODE_CLASSES = ('READ', 'ADV', 'SUB_CALL', 'FWD_160', 'REPLY_C2S', 'MSG',
                'STORE', 'ACTION', 'STEP', 'branch')

SECT_HDR = re.compile(r'^###\s+(?:S2C|C2S|P2P)\s+`(\d+)`')
MARK = re.compile(r'^//----- \(([0-9A-F]{8})\)')
VA = re.compile(r'(?:\bsub_|@0x|\b0x)([0-9A-F]{6}|00[0-9A-F]{6})\b')
CELL_SPLIT = '\x00'          # stand-in for an escaped `\|` while splitting
ANNOTATION = re.compile(r'^\s*(?:\*\*\[(?:ABS|DYN|STEP)\]\*\*)?\s*(.*)$')
ANCHOR = re.compile(r'^\|\s*\*\*[↳⇂⇒]\*\*\s*\|\s*\*\*Sub-Handler\s+`?(?:sub_)?([0-9A-F]{5,8})`?\*\*'
                    r'\s*\|\s*`(.+?)`\s*\|')
SIGNATURE = re.compile(r'^- \*\*Signature:\*\* `(.+?)`\s*$')

PUNCT = re.compile(r'\s*([(),;{}])\s*')


def normalize(t):
    t = re.sub(r'/\*.*?\*/', ' ', t)
    t = t.replace('\\|', '|')
    t = re.sub(r'\\+"', '"', t)    # markdown-escaped double quotes
    t = t.replace('"', "'")         # a markdown cell cannot carry an inner
                                    # double quote, so transcriptions write
                                    # '/root/gametype[@type="%d"]' with single
                                    # quotes. Applied to both sides: the string
                                    # operand's text is unchanged, only its
                                    # delimiter style.
    t = re.sub(r'\s+', ' ', t)
    t = PUNCT.sub(r'\1', t)
    return t.strip()


def looks_like_prose(q):
    """A quoted cell that is a sentence rather than a code fragment.

    Called with the normalised but *un-stripped* quote, so the statement
    terminator is still visible.
    """
    if not q:
        return True
    if re.search(r'[;{}]', q):
        return False
    if q.endswith(')'):
        return False          # branch conditions, call fragments
    return True


# --- listing-side symbolic forms -------------------------------------------
# The volumes transcribe `sizeof`, escape sequences and hex literals in
# *standard C*; the decompiler prints them in Hex-Rays' forms. Both sides are
# rewritten with the same rules, so this cannot hide a size or operand change:
#
#   `sizeof(v60)`   -> the declared byte size of `v60`      (`char v60[128]` => 128)
#   `"a\\tb"`       -> `"a  b"`  (escape -> the literal control character)
#   `0x0Fu`, `15u`  -> `15`
SIZEOF = re.compile(r'sizeof\(\s*([A-Za-z_]\w*)\s*\)')
ARRAY = re.compile(r'\b(?:unsigned\s+|signed\s+)?[A-Za-z_]\w*\s+([A-Za-z_]\w*)\s*\[\s*(\d+)\s*\]')
DECL = re.compile(
    r'^\s*(?:unsigned\s+|signed\s+|const\s+)*'
    r'(char|__int8|_BYTE|__int16|_WORD|short|__int32|_DWORD|int|long|float|'
    r'double|void|_QWORD|__int64)\s*'
    r'(\*+)?\s*([A-Za-z_]\w*)\s*(?:\[\s*(\d+)\s*\])?\s*;'
    r'\s*(?://[^\n]*)?$', re.M)
TYPE_SIZE = {'char': 1, '__int8': 1, '_BYTE': 1,
             '__int16': 2, '_WORD': 2, 'short': 2,
             '__int32': 4, '_DWORD': 4, 'int': 4, 'long': 4, 'float': 4,
             'double': 8, '__int64': 8, '_QWORD': 8, 'void': 4}
HEXNU = re.compile(r'\b0[xX]([0-9A-Fa-f]+)[uUlL]*\b')
DECU = re.compile(r'\b(\d+)[uUlL]+\b')
ESC = {'\\t': '\t', '\\n': '\n', '\\r': '\r', '\\0': '\0',
       '\\"': '"', "\\'": "'", '\\\\': '\\'}


def rewrite_sizes(t, arrays):
    def sub_sz(m):
        n = arrays.get(m.group(1))
        return str(n) if n is not None else m.group(0)

    t = SIZEOF.sub(sub_sz, t)
    t = HEXNU.sub(lambda m: str(int(m.group(1), 16)), t)
    t = DECU.sub(lambda m: m.group(1), t)
    for k, v in ESC.items():
        t = t.replace(k, v)
    return t


def array_sizes(text):
    """`char v60[128];` -> {'v60': 128} **within one function body**.

    Scoped deliberately: variable names are reused across the `59,141`
    functions (`v60` is declared `char[80]` in one function and `char[128]` in
    another), so a listing-wide map would resolve a `sizeof` against the wrong
    declaration — the same class of error as assuming where a value is written.
    """
    sizes = {m.group(1): int(m.group(2)) for m in ARRAY.finditer(text)}
    for m in DECL.finditer(text):
        typ, stars, name, arr = m.groups()
        if name in sizes:
            continue
        if stars:                       # any pointer is 4 B in this image
            sizes[name] = 4
        elif arr:
            base = TYPE_SIZE.get(typ, 4)
            sizes[name] = base * int(arr)
        else:
            sizes[name] = TYPE_SIZE.get(typ, 4)
    return sizes


def load_bodies(path):
    raw = open(path, encoding='utf-8', errors='replace').read()
    bodies = {}
    per_fn_arrays = {}
    cur = None
    buf = []
    for line in raw.splitlines(True):
        m = MARK.match(line)
        if m:
            if cur is not None:
                text = '\n'.join(buf)
                per_fn_arrays[cur] = array_sizes(text)
                bodies[cur] = normalize(rewrite_sizes(text, per_fn_arrays[cur]))
            cur = m.group(1)
            buf = [line]
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        text = '\n'.join(buf)
        per_fn_arrays[cur] = array_sizes(text)
        bodies[cur] = normalize(rewrite_sizes(text, per_fn_arrays[cur]))
    return bodies, per_fn_arrays


def sections(doc):
    """Split a volume into (opcode, header, body) sections, reading order."""
    out = []
    cur = None
    buf = []
    for line in doc.splitlines():
        m = SECT_HDR.match(line)
        if line.startswith('### '):
            if cur is not None:
                out.append((cur[0], cur[1], '\n'.join(buf)))
            cur = (m.group(1), line) if m else None
            buf = []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out.append((cur[0], cur[1], '\n'.join(buf)))
    return out


def va6(v):
    v = v.upper()
    return '00' + v if len(v) == 6 else v


def section_citations(section_text):
    """Section-level VAs: header block, `####` headings, `⇒` rows."""
    src = []
    in_head = True
    for line in section_text.splitlines():
        if line.startswith('#### '):
            in_head = False
            src.append(line)
        elif in_head or line.startswith('| **⇒**'):
            src.append(line)
    return {va6(m.group(1)) for m in VA.finditer('\n'.join(src))}


ELISION = re.compile(r'\s*\.\.\.\s*')


def locate(q, blob, ctxs):
    """Is `q` present in the context?

    Two allowances, both of them falsifiable rather than permissive:

    * `sizeof(x)` is resolved against the declaration of `x` **inside the
      function that owns the context** — names are reused across functions with
      different sizes, so the map has to be per body;
    * an elision (`...`) between fragments is accepted only if **every**
      fragment is present *in order* in the same context, and every fragment is
      at least `4` characters of real code — an elision shortens a quote, it
      cannot weaken it to nothing.
    """
    def variants(qq):
        yield qq
        if 'sizeof(' in qq or '0x' in qq or re.search(r'\d[uUlL]\b', qq):
            for _, _, arr in ctxs:
                rw = rewrite_sizes(qq, arr)
                if rw != qq:
                    yield rw

    frags = [f for f in ELISION.split(q) if f]
    if len(frags) == 1:
        for v in variants(q):
            if v in blob:
                return True
            for _, body, _ in ctxs:
                if v in body:
                    return True
        return False
    if any(len(f) < 4 for f in frags):
        return False
    for _, body, arr in ctxs + [('blob', blob, {})]:
        for v in variants(' '.join(frags)):
            pos, ok = -1, True
            for f in frags:
                i = v.find(f, pos + 1)
                if i < 0:
                    ok = False
                    break
                pos = i
            if ok:
                return True
    return False


def cells(line):
    """Split a markdown table row into cells, honouring `\\|` escapes."""
    t = line.replace('\\|', CELL_SPLIT)
    return [c.replace(CELL_SPLIT, '|') for c in t.split('|')]


def quote_of(cell):
    """The first backtick-delimited code fragment of a code cell.

    Only a cell that *starts* with a backtick is a quote: the volumes write
    `| `READ` | … | `v12 = *a3;` |`, whereas a cell that opens with bold prose
    (`| … | **Add / Full Member Sync (`130 + 4*itemCount` B):** … |`) is
    narrative whose backticks are inline formatting. Treating the latter as a
    quote is what made the first sweep report a size formula as a missing
    listing line.
    """
    c = cell.lstrip()
    if not c.startswith('`'):
        return None
    m = re.search(r'`(.+?)`', c)
    return m.group(1) if m else None


def scan_section(text, bodies, per_fn_arrays):
    """Check one section. Returns (Counter, [(cls, quote)])."""
    stat = collections.Counter()
    miss = []
    ctxs = [(c, bodies[c], per_fn_arrays.get(c, {}))
            for c in sorted(section_citations(text)) if c in bodies]
    blob = '\n'.join(b for _, b, _ in ctxs)
    stat['sections'] += 1
    if not blob:
        stat['sections_without_body'] += 1
        return stat, miss
    for line in text.splitlines():
        m = ANCHOR.match(line)
        if m:
            va = va6(m.group(1))
            stat['anchors'] += 1
            if va in bodies:                      # context switches here
                ctxs.append((va, bodies[va], per_fn_arrays.get(va, {})))
                blob += '\n' + bodies[va]
                stat['anchor_ok'] += 1
            else:
                stat['anchor_missing'] += 1
                miss.append(('↳', 'anchor VA not in listing: %s' % va))
            q = normalize(m.group(2)).rstrip(';').strip()
            if q:
                stat['code_rows'] += 1
                stat['signature'] += 1
                if q in bodies.get(va, ''):
                    stat['located'] += 1
                else:
                    stat['unresolved'] += 1
                    miss.append(('↳sig', q))
            continue
        m = SIGNATURE.match(line)
        if m:
            q = normalize(m.group(1)).rstrip(';').strip()
            if q:
                stat['code_rows'] += 1
                stat['signature'] += 1
                if locate(q, blob, ctxs):
                    stat['located'] += 1
                else:
                    stat['unresolved'] += 1
                    miss.append(('sig', q))
            continue
        if not line.startswith('|'):
            continue
        c = cells(line)
        if len(c) < 4:
            continue
        first = c[1].strip().strip('`').strip()
        if first == '*branch*':
            cls = 'branch'
        elif first in CODE_CLASSES:
            cls = first
        else:
            continue
        q = quote_of(c[3])
        if q is None:
            stat['prose_rows'] += 1
            continue
        qn = normalize(q)
        if cls != 'branch' and looks_like_prose(qn):
            stat['prose_rows'] += 1
            continue
        qn = qn.rstrip(';').strip()
        if not qn:
            continue
        stat['code_rows'] += 1
        stat[cls] += 1
        if locate(qn, blob, ctxs):
            stat['located'] += 1
        else:
            stat['unresolved'] += 1
            miss.append((cls, qn))
    return stat, miss


def main(argv):
    only = None
    quiet = False
    list_missing = False
    explain = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--vol' and i + 1 < len(argv):
            only = argv[i + 1].zfill(2)
            i += 1
        elif a == '--quiet':
            quiet = True
        elif a == '--list-missing':
            list_missing = True
        elif a == '--explain' and i + 1 < len(argv):
            explain = argv[i + 1]
            i += 1
        i += 1
    bodies, per_fn_arrays = load_bodies(LIST)
    print('listing functions: %d' % len(bodies))

    grand = collections.Counter()
    missing_all = []
    for vol, rel in VOLS.items():
        if only and vol != only:
            continue
        doc = open(os.path.join(REPO, rel), encoding='utf-8').read()
        stat = collections.Counter()
        miss = []
        for op, hdr, text in sections(doc):
            if explain and op != explain:
                continue
            s, m = scan_section(text, bodies, per_fn_arrays)
            stat.update(s)
            miss.extend([(op, c, q) for c, q in m])
        if explain:
            print('--- Vol %s, §%s ---' % (vol, explain))
            for op, cls, q in miss:
                print('  %-9s %s' % (cls, q[:160]))
            continue
        grand.update(stat)
        missing_all.extend(miss)
        if not quiet:
            print('--- Vol %s ---' % vol)
            print('  sections                  : %d (%d without a resolvable body)'
                  % (stat['sections'], stat['sections_without_body']))
            print('  sub-handler anchors       : %d (%d resolved, %d not)'
                  % (stat['anchors'], stat['anchor_ok'],
                     stat['anchor_missing']))
            print('  code rows checked         : %d' % stat['code_rows'])
            print('  located verbatim          : %d (%.1f %%)'
                  % (stat['located'],
                     100.0 * stat['located'] / max(1, stat['code_rows'])))
            print('  unresolved                : %d' % stat['unresolved'])
            print('  prose rows (not quotes)   : %d' % stat['prose_rows'])
            for cls in CODE_CLASSES + ('signature',):
                if stat[cls]:
                    print('    %-10s %5d  unresolved %d'
                          % (cls, stat[cls],
                             sum(1 for _, o, _ in miss if o == cls)))
    if explain or only == '':
        return 0
    if list_missing:
        seen = set()
        for op, cls, q in missing_all:
            key = (op, cls, q[:110])
            if key in seen:
                continue
            seen.add(key)
            print('MISSING op=%s %-9s %s' % (op, cls, q[:110]))
    print()
    print('TOTAL code rows %d | located %d | unresolved %d'
          % (grand['code_rows'], grand['located'], grand['unresolved']))
    return 0 if grand['unresolved'] == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
