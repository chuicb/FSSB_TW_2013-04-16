#!/usr/bin/env python3
"""Check reviewed login send/receive fingerprints and direct-call inventory.
This detects drift; it does not prove decompiler output or request/response pairing.
"""
import json
import re
import struct
from pathlib import Path
from check_verified_layouts import source_digest

HERE = Path(__file__).resolve().parent


def main():
    source = (HERE.parent / 'FreeStyleU_DEVM.exe.c').read_text()
    evidence = json.loads((HERE / 'login_send_evidence.json').read_text())
    for item in evidence['sources']:
        if source_digest(source, item['function']) != item['source_sha256']:
            raise SystemExit(f"Login evidence changed: {item['function']}; review required")
    # Read only reviewed PE32 vtable entries; no pefile dependency or executable launch.
    image = (HERE.parent / 'FreeStyleU_DEVM.exe').read_bytes()
    pe = struct.unpack_from('<I', image, 0x3c)[0]
    if image[pe:pe + 4] != b'PE\0\0':
        raise SystemExit('Invalid PE signature')
    optional = pe + 24
    if struct.unpack_from('<H', image, optional)[0] != 0x10b:
        raise SystemExit('Expected PE32 image')
    base = struct.unpack_from('<I', image, optional + 28)[0]
    count = struct.unpack_from('<H', image, pe + 6)[0]
    size = struct.unpack_from('<H', image, pe + 20)[0]
    sections = [struct.unpack_from('<IIII', image, optional + size + 40 * i + 8)
                for i in range(count)]
    for item in evidence['vtable_slots']:
        rva = int(item['vtable'], 16) + item['slot'] * 4 - base
        actual = None
        for _, va, raw_size, raw in sections:
            if va <= rva and rva + 4 <= va + raw_size:
                actual = struct.unpack_from('<I', image, raw + rva - va)[0]
                break
        if actual != int(item['target'], 16):
            raise SystemExit(f"Vtable changed: {item}; review required")
    # Enumerate direct decimal literal sends, not indirect calls or runtime reachability.
    observed = {1003: set(), 1023: set(), 15001: set(), 6099: set()}
    address = None
    for line in source.splitlines():
        marker = re.match(r'//----- \(([0-9A-F]{8})\)', line)
        if marker:
            address = marker[1]
        call = re.search(r'sub_C6E600\((1003|1023|15001|6099),', line)
        if call:
            observed[int(call[1])].add(address)
    reviewed = {a for group in evidence['groups'] for a in group['functions']}
    if observed != {1003: reviewed, 1023: reviewed, 15001: {'00728EC0'}, 6099: {'0061E7A0'}}:
        raise SystemExit('Direct login send inventory changed; review required')
    print(f"OK: {len(evidence['sources'])} source fingerprints (send/receive/transition), {len(evidence['vtable_slots'])} PE vtable slots; 9 direct 1003/1023 sender functions, 1 direct 15001 sender, 1 direct 6099 sender; not wire proof")


if __name__ == '__main__':
    main()
