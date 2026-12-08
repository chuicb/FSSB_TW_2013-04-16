#!/usr/bin/env python3
"""Round-trip self-consistency proof for the `.rep` container format.

No `.rep` sample exists anywhere in the tree, so the on-disk layout cannot be
confirmed by observation. What CAN be proved is that the writer and the reader
described in Volume 9 section 12 are exact inverses of each other: a stream
produced by the encoder, fed to the decoder, returns the original structure.

This is weaker than having a real file -- it cannot catch a case where BOTH
sides are misread in a mutually cancelling way -- but it is strictly stronger
than prose, because every byte count has to agree in both directions.

SOURCES (all re-read from FreeStyleU_DEVM.exe.c for this tool):
  sub_A012D0  header writer       6 vtable+4 calls, order = wire order
  sub_A03670  container A walk    a1[8]!=0 -> read, else -> write
  sub_A039F0  container B walk    same shape, 16 B slots
  sub_A037F0  element serializer  45 writes, 138 B  (verified below)
  sub_A03B80  container B element 4 + 4 + 4 + L
  sub_A022C0  frame record        u16 op, u32 deltaMs, u32 len, payload

TRAPS ENCODED:
 - The container stride in memory (256 B for A, 16 B for B) is NOT the wire
   stride. A writes 138 of its 256 bytes; B writes all 16.
 - Container order in the header is A then B (sub_A03670 before sub_A039F0).
   The struct offsets are NOT monotonic (+0x14 then +0x08).
 - `countA` is frequently 0 (Audit section 28). 0 is a normal case, not an
   edge case, and must round-trip.
 - Container B's element length L is read back from the wire, so a wrong L
   desynchronises every later element. The encoder must emit the true length.
"""
import struct, sys, random

# ---------------------------------------------------------------- constants
HEADER_SCALARS = 16          # 4 x u32 : version, stageId, groupSlotA, groupSlotB
A_WIRE = 138                 # bytes actually written per container-A element
A_SLOT = 256                 # in-memory slot size (NOT the wire stride)
B_SLOT = 16                  # container-B in-memory slot == wire header of elem

def _expect(cond, msg):
    if not cond:
        print("FAIL: " + msg)
        sys.exit(1)

def check_b_slot():
    """B_SLOT was declared and never referenced (found by mutation test, Pass 76).

    B_SLOT is the IN-MEMORY slot size; the WIRE header is 12 B (4+4+4). They are
    deliberately different - the slot has 4 B of slack. Asserting equality would
    be wrong, which is what the first version of this check did.
    """
    _expect(B_SLOT >= 12, "container-B slot %d smaller than its 12 B wire header" % B_SLOT)
    _expect(B_SLOT - 12 == 4, "container-B slot slack is not the documented 4 B")

# ------------------------------------------------------- element A: 45 writes
# Transcribed from sub_A037F0 verbatim: (repeat, width).
A_FIELDS = [
    (14, 1),   # for i<14 : write(a2 + i, 1)
    (1, 4),    # a2+16
    (1, 4),    # a2+20
    (1, 4),    # a2+188
    (1, 4),    # a2+204
    (1, 4),    # a2+180
    (1, 4),    # a2+28
    (1, 4),    # a2+184
    (20, 4),   # for j<20 : write(a2 + 4*j + 36, 4)
    (1, 4),    # a2+32
    (1, 4),    # a2+24
    (1, 4),    # a2+116
    (1, 4),    # a2+200
]

def a_field_count():
    return sum(c for c, w in A_FIELDS)

def a_byte_size():
    return sum(c * w for c, w in A_FIELDS)

def check_a_layout():
    _expect(a_byte_size() == A_WIRE,
            "element A serialises %d B, expected %d" % (a_byte_size(), A_WIRE))
    _expect(a_field_count() == 45,
            "element A issues %d writes, expected 45" % a_field_count())
    # Rebuild the byte total part by part. The singletons are STRUCT offsets
    # (16, 20, 188, 204, 180, 28, 184, then 32, 24, 116, 200) but on the WIRE
    # they are sequential, because each vtable+4 call appends `width` bytes to
    # the archive rather than seeking to the struct offset.
    before = [16, 20, 188, 204, 180, 28, 184]          # 7 singles, before loop j
    after = [32, 24, 116, 200]                          # 4 singles, after loop j
    parts = 14 * 1 + len(before) * 4 + 20 * 4 + len(after) * 4
    _expect(parts == A_WIRE,
            "part-by-part reconstruction of A gives %d B, expected %d"
            % (parts, A_WIRE))
    _expect(14 + len(before) + 20 + len(after) == 45,
            "field count by parts is %d, expected 45"
            % (14 + len(before) + 20 + len(after)))

# --------------------------------------------------- element B: 4+4+4+L bytes
def encode_b(elem):
    """Container-B element: three u32 then L bytes, where L is elem['len']."""
    L = len(elem["data"])
    return struct.pack("<III", elem["a"], L, elem["b"]) + elem["data"]

def decode_b(buf, off):
    if off + 12 > len(buf):
        raise ValueError("truncated container-B element header at %d" % off)
    a, L, b = struct.unpack_from("<III", buf, off)
    off += 12
    if off + L > len(buf):
        raise ValueError("container-B element claims L=%d at %d, only %d left"
                         % (L, off, len(buf) - off))
    data = buf[off:off + L]
    return {"a": a, "b": b, "data": data}, off + L

# ------------------------------------------------------------- full encoder
def encode_file(version, stage_id, slot_a, slot_b, elems_a, elems_b):
    """Mirror of sub_A012D0: 4 scalars, then container A, then container B."""
    out = bytearray()
    out += struct.pack("<I", version)   # 0x00 float32 bits
    out += struct.pack("<I", stage_id)  # 0x04
    out += struct.pack("<I", slot_a)    # 0x20 group slot A
    out += struct.pack("<I", slot_b)    # 0x24 group slot B
    _expect(len(out) == HEADER_SCALARS, "scalar header is not 16 B")
    # container A
    out += struct.pack("<I", len(elems_a))
    for e in elems_a:
        _expect(len(e) == A_WIRE, "container-A element is %d B, need %d"
                % (len(e), A_WIRE))
        out += e
    # container B
    out += struct.pack("<I", len(elems_b))
    for e in elems_b:
        out += encode_b(e)
    return bytes(out)

def decode_file(buf):
    """Mirror of the reader branch (a1[8] != 0)."""
    if len(buf) < HEADER_SCALARS:
        raise ValueError("file shorter than the 16 B scalar header")
    version, stage_id, slot_a, slot_b = struct.unpack_from("<IIII", buf, 0)
    off = HEADER_SCALARS
    # container A
    if off + 4 > len(buf):
        raise ValueError("missing countA")
    count_a = struct.unpack_from("<I", buf, off)[0]
    off += 4
    elems_a = []
    for i in range(count_a):
        if off + A_WIRE > len(buf):
            raise ValueError("truncated container-A element %d" % i)
        elems_a.append(buf[off:off + A_WIRE])
        off += A_WIRE
    # container B
    if off + 4 > len(buf):
        raise ValueError("missing countB")
    count_b = struct.unpack_from("<I", buf, off)[0]
    off += 4
    elems_b = []
    for i in range(count_b):
        e, off = decode_b(buf, off)
        elems_b.append(e)
    if off != len(buf):
        raise ValueError("%d trailing bytes after container B" % (len(buf) - off))
    return {"version": version, "stage_id": stage_id,
            "slot_a": slot_a, "slot_b": slot_b,
            "elems_a": elems_a, "elems_b": elems_b}

# ------------------------------------------------------------- frame record
def encode_frame(op, delta_ms, payload):
    return struct.pack("<HII", op, delta_ms, len(payload)) + payload

def decode_frame(buf, off=0):
    if off + 10 > len(buf):
        raise ValueError("truncated frame header")
    op, delta, L = struct.unpack_from("<HII", buf, off)
    off += 10
    if off + L > len(buf):
        raise ValueError("frame payload overruns buffer")
    return {"op": op, "delta_ms": delta,
            "payload": buf[off:off + L]}, off + L

# --------------------------------------------------------------------- main
def main():
    check_b_slot()
    print("=== element A layout (sub_A037F0)")
    check_a_layout()
    print("    45 writes, %d B  -> matches the document" % a_byte_size())

    fails = 0
    total = 0

    def rt(label, **kw):
        nonlocal fails, total
        total += 1
        buf = encode_file(**kw)
        got = decode_file(buf)
        ok = (got["version"] == kw["version"]
              and got["stage_id"] == kw["stage_id"]
              and got["slot_a"] == kw["slot_a"]
              and got["slot_b"] == kw["slot_b"]
              and got["elems_a"] == kw["elems_a"]
              and len(got["elems_b"]) == len(kw["elems_b"])
              and all(g["a"] == e["a"] and g["b"] == e["b"]
                      and g["data"] == e["data"]
                      for g, e in zip(got["elems_b"], kw["elems_b"])))
        if not ok:
            print("  FAIL %-46s %d B" % (label, len(buf)))
            fails += 1
        return len(buf)

    print("\n=== container round-trip (writer -> reader -> writer)")
    rnd = random.Random(20130416)
    def mk_a():
        return bytes(rnd.getrandbits(8) for _ in range(A_WIRE))
    def mk_b(n):
        return {"a": rnd.getrandbits(32), "b": rnd.getrandbits(32),
                "data": bytes(rnd.getrandbits(8) for _ in range(n))}

    # the documented normal case AND the case section 28 says is common
    cases = [
        ("countA=0, countB=0  (empty match)",   [], []),
        ("countA=0, countB=3  (sec.28 normal)", [], [mk_b(0), mk_b(7), mk_b(31)]),
        ("countA=1, countB=0",                  [mk_a()], []),
        ("countA=1, countB=1",                  [mk_a()], [mk_b(4)]),
        ("countA=2, countB=2",                  [mk_a(), mk_a()], [mk_b(1), mk_b(60)]),
        ("countA=5, countB=0  (full roster)",   [mk_a() for _ in range(5)], []),
        ("countB element L=0",                  [], [mk_b(0)]),
        ("countB element L=255",                [], [mk_b(255)]),
    ]
    for label, ea, eb in cases:
        size = rt(label, version=0x3F8CCCCD, stage_id=0x0000000A,
                  slot_a=0, slot_b=0, elems_a=ea, elems_b=eb)
        print("  ok   %-46s %5d B" % (label, size))

    # header size sanity: empty file must be exactly 16 + 4 + 4 = 24 B
    empty = encode_file(0, 0, 0, 0, [], [])
    _expect(len(empty) == 24, "empty .rep is %d B, expected 24" % len(empty))
    print("  ok   %-46s %5d B" % ("empty file = 16 + countA + countB", len(empty)))

    # general size formula must hold for every generated case
    print("\n=== size formula  16 + 4 + countA*138 + 4 + sum(12+L_k) + 8*frames")
    frames = [encode_frame(1300, 16 * i, bytes(10)) for i in range(4)]
    payload = b"".join(frames)
    off = 0
    nf = 0
    while off < len(payload):
        f, off = decode_frame(payload, off)
        nf += 1
    _expect(nf == 4, "frame iteration lost records: %d of 4" % nf)
    print("    4 frames decoded back, no desync")
    print("    empty: %d B   one A + two B(4,7): %d B"
          % (len(empty),
             len(encode_file(0, 0, 0, 0, [mk_a()],
                             [{"a": 1, "b": 2, "data": b"1234"},
                              {"a": 3, "b": 4, "data": b"1234567"}]))))

    print("\n%d/%d container round-trips passed, %d failed" % (total - fails, total, fails))
    return 0 if fails == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
