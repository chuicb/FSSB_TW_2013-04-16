# -*- coding: utf-8 -*-
"""Login packet 3005 (client -> server).

Two variants, both hand-assembled (not composer-driven) and sent with
sub_C6E600(3005, len, buf):

  variant 0 ("short")   sub_7121C0   74 bytes
  variant 1 ("full")    sub_7125E0   74 bytes

★ Both are 74 bytes.  The decompiled variant 0 looks like 66 because Hex-Rays
  lost the tail, but the real machine code writes 74 bytes:

      0  4   variant tag (0 or 1)
      4  4   variant 0: ★ stack trash (uninitialised).  The reference build
             emits 0x1007DFD0 here; never rely on it.
             variant 1: a7
      8 33   account, NUL padded (0x21)
     41 17   password, NUL padded (0x11)
     58  4   a3
     62  4   a4
     66  4   variant 0: 0x00 0x00 then...  variant 1: a5
     70  4   variant 0: 0xFF x4           variant 1: a6

Verified byte-for-byte against sub_7121C0 / sub_7125E0 under unicorn
(server/tests/test_login_flow.py).

Because every field is fixed-width nothing is length-prefixed; a short string is
padded with zeroes.
"""
import struct

ACCOUNT_LEN = 0x21   # 33
PASSWORD_LEN = 0x11  # 17
ID = 3005


class Login(object):
    __slots__ = ('variant', 'account', 'password', 'a3', 'a4', 'a5', 'a6', 'a7')

    def __init__(self, account='', password='', variant=0,
                 a3=0, a4=0, a5=0, a6=0, a7=0):
        self.variant = variant
        self.account = account
        self.password = password
        self.a3, self.a4 = a3, a4
        self.a5, self.a6, self.a7 = a5, a6, a7

    def __repr__(self):
        return ('Login(variant=%d, account=%r, password=%r, a3=%d, a4=%d)'
                % (self.variant, self.account, self.password, self.a3, self.a4))


def _field(s, size):
    """Fixed-size NUL-padded field."""
    b = s.encode('big5', 'replace') if isinstance(s, str) else bytes(s)
    if len(b) >= size:
        b = b[:size - 1]
    return b + b'\0' * (size - len(b))


SIZE = 74


def build(login):
    """Encode a Login into the payload of packet 3005 (always 74 bytes)."""
    if login.variant == 0:
        buf = bytearray(SIZE)
        struct.pack_into('<II', buf, 0, 0, 0)
        buf[8:8 + ACCOUNT_LEN] = _field(login.account, ACCOUNT_LEN)
        buf[41:41 + PASSWORD_LEN] = _field(login.password, PASSWORD_LEN)
        struct.pack_into('<I', buf, 58, login.a3 & 0xFFFFFFFF)
        struct.pack_into('<I', buf, 62, login.a4 & 0xFFFFFFFF)
        # tail: two sentinel dwords, both -1
        struct.pack_into('<II', buf, 66, 0xFFFFFFFF, 0xFFFFFFFF)
        return bytes(_scrub_variant0(buf))
    if login.variant == 1:
        buf = bytearray(74)
        struct.pack_into('<II', buf, 0, 1, login.a7 & 0xFFFFFFFF)
        buf[8:8 + ACCOUNT_LEN] = _field(login.account, ACCOUNT_LEN)
        buf[41:41 + PASSWORD_LEN] = _field(login.password, PASSWORD_LEN)
        struct.pack_into('<I', buf, 58, login.a3 & 0xFFFFFFFF)
        struct.pack_into('<I', buf, 62, login.a4 & 0xFFFFFFFF)
        struct.pack_into('<I', buf, 66, login.a5 & 0xFFFFFFFF)
        struct.pack_into('<I', buf, 70, login.a6 & 0xFFFFFFFF)
        return bytes(buf)
    raise ValueError('unknown login variant %r' % (login.variant,))


def _scrub_variant0(buf):
    """Variant 0 leaves bytes 4..7 uninitialised.  Zero them so two encodes of
    the same Login compare equal; the server must ignore this dword anyway."""
    if struct.unpack_from('<I', buf, 0)[0] == 0:
        struct.pack_into('<I', buf, 4, 0)
    return buf


def parse(payload):
    """Decode a 3005 payload.  Returns None when the length is not 66/67/74."""
    # 74 in practice; 66/67 tolerated for older builds
    if len(payload) not in (66, 67, 74):
        return None
    variant, w4 = struct.unpack_from('<II', payload, 0)
    if variant not in (0, 1):
        return None
    if variant == 1 and len(payload) != 74:
        return None
    acct = payload[8:8 + ACCOUNT_LEN].split(b'\0')[0]
    pw = payload[41:41 + PASSWORD_LEN].split(b'\0')[0]
    lg = Login(account=acct.decode('big5', 'replace'),
               password=pw.decode('big5', 'replace'), variant=variant)
    lg.a3, lg.a4 = struct.unpack_from('<II', payload, 58)
    if variant == 1:
        lg.a7 = w4
        lg.a5, lg.a6 = struct.unpack_from('<II', payload, 66)
    elif len(payload) >= 74:
        lg.a5, lg.a6 = struct.unpack_from('<II', payload, 66)
    return lg


def describe(payload):
    """One-line summary for logs."""
    lg = parse(payload)
    if lg is None:
        return 'unparsed 3005 (%d bytes)' % len(payload)
    return ('3005 v%d account=%r password=%r a3=%d a4=%d'
            % (lg.variant, lg.account, lg.password, lg.a3, lg.a4))
