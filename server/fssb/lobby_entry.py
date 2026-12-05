# -*- coding: utf-8 -*-
"""The two packets the client sends *by itself* when it enters the lobby.

`CInterfaceLayer_Lobby::sub_6EE640` is the layer's vtable[41] - the "enter"
hook.  At the end of it, after it has already filled the player panel from
local memory (`sub_70F350`), it sends exactly two packets:

    370564  v170 = sub_C6E600(6167, 0, v160);
    370566  sub_C6E650(32118, 6167, v170, v162[0]);

    370683  v134 = sub_C6E600(7415, v132 - (_BYTE *)&v131, &v131);
    370685  sub_C6E650(32118, 7415, v134, v133);

`sub_C6E600` is the send entry point, so those are (id, length, payload).

    6167  length 0          an empty "I am here" ping
    7415  length 4          0xFFFFFFFF, copied verbatim at 0x6F001E:
                            `mov [ebp-0x20CC], 0xFFFFFFFF` then `push 4` +
                            `call memcpy`

Neither id has a case in either lobby dispatcher (`sub_5ECE70`, `sub_6F4690`),
which is what makes them interesting: the client sends them and never expects
an answer.  So the server's only job is to accept them quietly.

Ordering, from the same function: the panel is filled locally first
(`sub_70F350`), then 6167, then 7415.

See analysis/10_lobby_entry.md
"""

ID_HELLO = 6167
ID_ENTER = 7415

HELLO_SIZE = 0
ENTER_SIZE = 4

#: The four bytes 7415 always carries.
ENTER_PAYLOAD = b'\xFF\xFF\xFF\xFF'

#: Sender of both, as the second argument to sub_C6E650 (the log tag).
LOG_TAG = 32118


class Entry(object):
    """What the client announced when it walked into the lobby."""

    __slots__ = ('hello_len', 'enter_payload')

    def __init__(self, hello_len=0, enter_payload=ENTER_PAYLOAD):
        self.hello_len = hello_len
        self.enter_payload = enter_payload

    def __repr__(self):
        return 'Entry(hello=%d bytes, enter=%r)' % (
            self.hello_len, self.enter_payload)


def build_hello():
    """The empty 6167."""
    return b''


def build_enter():
    """The four-byte 7415."""
    return ENTER_PAYLOAD


def parse_hello(payload):
    """6167 should be empty; accept anything but report the length."""
    return Entry(hello_len=len(payload), enter_payload=b'')


def parse_enter(payload):
    """7415 carries one dword (0xFFFFFFFF in the shipped client)."""
    return Entry(hello_len=0, enter_payload=bytes(payload))


def describe(payload, pid=ID_HELLO):
    if pid == ID_HELLO:
        if not payload:
            return '6167 hello (empty)'
        return '6167 hello (%d unexpected bytes)' % len(payload)
    if pid == ID_ENTER:
        if len(payload) == ENTER_SIZE:
            return '7415 enter (%s)' % payload.hex(' ')
        return '7415 enter (%d bytes: %s)' % (len(payload), payload.hex(' '))
    return '%d (%d bytes)' % (pid, len(payload))
