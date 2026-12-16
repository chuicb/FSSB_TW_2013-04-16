"""Read the two *specific* build artifacts. No Windows code is executed."""

from __future__ import annotations

import bisect
import csv
import hashlib
import re
import struct
from collections import defaultdict
from contextlib import ExitStack, contextmanager
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / 'docs' / 'generated'
EXE = ROOT / 'FreeStyleU_DEVM.exe'
IDA = ROOT / 'FreeStyleU_DEVM.exe.c'
BASE = 0x400000
MAX_OPEN_TABLES = 32


def require(value, reason):
    if not value:
        raise ValueError(reason)


def single(x):
    """Round one storage or arithmetic result to IEEE 754 binary32, not the whole x87 calculation."""
    return struct.unpack('<f', struct.pack('<f', float(x)))[0]


def checked(path: Path, sha: str) -> bytes:
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == sha, f'Not the audited build: {path.name}')
    return data


def image() -> bytes:
    return checked(EXE, 'c3c13963c663e24457997b9e83cb1d7ccc79eb4d300f93193cd9a08341813914')


def source() -> list[str]:
    data = checked(IDA, 'ee63f1f6d678370b390ad81ba22276f7adc4974f39860b28393337a77ed39f1e')
    return [''] + data.decode('utf-8', 'replace').split('\n')  # IDA line numbers start at one


def publish(name: str, lines: list[str], check: bool):
    path = OUTPUT / name
    contents = ('\n'.join(lines).rstrip() + '\n').encode()
    if check:
        require(path.read_bytes() == contents, f'Drift: {path}')
    else:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)
    print(f'{name}: {len(contents):,} bytes')


@contextmanager
def exports(enabled, schemas):
    """Optional local evidence tables. Never publish half-written TSVs after a failed check."""
    if not enabled:
        yield lambda *_: None
        return
    folder = ROOT / '.cache' / 'audit'
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as tmp:
        with ExitStack() as stack:
            writers = {}
            widths = {}

            def writer(name):
                # Reports usually write a few related tables at a time. Bound open files even when
                # exporting hundreds of them, and append if a later report revisits a table.
                if name not in writers:
                    if len(writers) >= MAX_OPEN_TABLES:
                        stack.close()
                        writers.clear()
                    path = Path(tmp) / f'{name}.tsv'
                    f = stack.enter_context(path.open('a', newline='', encoding='utf-8'))
                    writers[name] = csv.writer(f, delimiter='\t', lineterminator='\n')
                return writers[name]

            for name, columns in schemas.items():
                header = columns.split()
                widths[name] = len(header)
                writer(name).writerow(header)

            def record(name, *values):
                require(
                    len(values) == widths[name], f'{name}: expected {widths[name]} columns, got {len(values)}'
                )
                writer(name).writerow(values)

            yield record
        for name in schemas:
            (Path(tmp) / f'{name}.tsv').replace(folder / f'{name}.tsv')


def counts(c):
    return '、'.join(f'{k or "無副檔名"}={v:,}' for k, v in sorted(c.items(), key=lambda t: (-t[1], t[0])))


def cell(x):
    return (
        str(x)
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('|', '&#124;')
        .replace('\n', ' ')
        .replace('\r', '')
    )


def row(*cols):
    return '| ' + ' | '.join(map(cell, cols)) + ' |'


def table(*cols):
    return ['', row(*cols), row(*(['---'] * len(cols)))]


class Client:
    def __init__(self):
        import capstone

        self.lines = source()
        self.pe = image()
        (nt,) = struct.unpack_from('<I', self.pe, 60)
        require(self.pe[nt : nt + 6] == b'PE\0\0L\x01' and self.u32(BASE + nt + 52) == BASE, 'PE32 i386')
        # For this build only, the first three sections have raw offsets == RVA.
        sec = nt + 24 + struct.unpack_from('<H', self.pe, nt + 20)[0]
        for pos, label in [(sec, b'.text'), (sec + 40, b'.rdata'), (sec + 80, b'.data')]:
            name, _, rva, size, offset = struct.unpack_from('<8sIIII', self.pe, pos)
            require(name.rstrip(b'\0') == label and offset == rva, 'unexpected section layout')
            if label == b'.text':
                self.text = (rva, rva + size)
        self.md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
        self.md.skipdata = True  # embedded tables after functions
        self.line: dict[int, int] = {}
        self.vt: dict[str, int] = {}
        self.sigs: dict[int, str] = {}
        for i, s in enumerate(self.lines):
            if s.startswith('//----- ('):
                fn = int(s[9:17], 16)
                self.line[fn] = i
                sig = next((t for t in self.lines[i + 1 : i + 7] if t and not t.startswith('//')), '')
                self.sigs[fn] = sig
            elif s.startswith('// ') and 'vftable' in s:
                m = re.match(
                    r'// ([A-F0-9]+): using guessed type void \*(C(?:Interface|Logic)Layer_\w+)::`vftable', s
                )
                if m:
                    self.vt[m[2]] = int(m[1], 16)
        self.fns = list(self.line)
        require(len(self.line) == 59141 and sorted(self.fns) == self.fns, 'function boundaries')
        self.starts = list(self.line.values())
        self.stops = dict(zip(self.fns, self.starts[1:] + [len(self.lines)], strict=True))
        self.ends = dict(zip(self.fns, self.fns[1:] + [BASE + self.text[1]], strict=True))
        self.asm = lru_cache(maxsize=40)(self._disassemble)

    def fn(self, line: int) -> int:
        # Declarations (including function prototypes) precede the first address marker.
        require(self.starts[0] <= line < len(self.lines), f'C line outside indexed functions: L{line}')
        return self.fns[bisect.bisect_right(self.starts, line) - 1]

    def fn_at(self, va: int) -> int:
        """Nearest preceding decompilation boundary, not a PDB function extent."""
        require(self.fns[0] <= va < BASE + self.text[1], f'call outside indexed text: {va:X}')
        return self.fns[bisect.bisect_right(self.fns, va) - 1]

    def u32(self, va: int) -> int:
        return struct.unpack_from('<I', self.pe, va - BASE)[0]

    def body(self, fn: int) -> list[str]:
        return self.lines[self.line[fn] : self.stops[fn]]

    def _disassemble(self, fn: int) -> list[tuple[int, str, str]]:
        code = self.pe[fn - BASE : self.ends[fn] - BASE]
        return [(va, ins, args) for va, _, ins, args in self.md.disasm_lite(code, fn)]

    def xrefs(self, targets: set[int]) -> dict[int, list[int]]:
        """Independent census of E8 rel32 in .text. Callers also check instruction boundaries."""
        matches = defaultdict(list)
        start, end = self.text
        for m in re.finditer(b'\xe8', self.pe[start : end - 4]):
            va = BASE + start + m.start()
            target = (va + 5 + self.u32(va + 1)) & 0xFFFFFFFF
            if target in targets:
                matches[target].append(va)
        return matches


def instructions(c, anchors):
    """Check individual review anchors against decodes from function boundaries, not arbitrary byte offsets."""
    for pc, expected in anchors.items():
        actual = next((f'{op} {arg}'.rstrip() for va, op, arg in c.asm(c.fn_at(pc)) if va == pc), None)
        require(actual == expected, f'{pc:X}: expected {expected}, got {actual}')
