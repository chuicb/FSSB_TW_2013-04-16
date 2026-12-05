# -*- coding: utf-8 -*-
"""Packets 3006 and 3008 - the room screen's status and error reports.

Both handlers front-load their reads, so the payload sizes are certain from the
machine code:

    sub_707E00 (3006)  push 4 -> memcpy, add 4,  three times   = 12 bytes
    sub_7083E0 (3008)  push 4 -> memcpy, add 4,  four  times   = 16 bytes

3006
----
    off  size  name      handler field
      0    4   mode      v30
      4    4   arg       v32
      8    4   code      v31

`code` is the interesting one.  It is checked three times:

    if (mode != 0)      { if (mode == 1 && code == 0) show view 5 }   // sub_805F10
    else if (code == 0) { show view 0, set *(this+4824) = 1 }
    switch (code) {
      case -20: message "T_MSG_TOURNAMENT_014"
      case -21: message "T_MSG_MATCH_072"
      case -31: message sub_5E0D90(sub_603800(), 0)
    }

The -20/-21/-31 arms return straight away, so they are terminal: the payload
carries an error code and the client only shows a message.  Everything else
falls through to the view switch above.

3008
----
    off  size  name     handler field
      0    4   mode     v48
      4    4   arg      v49
      8    4   code     v51
     12    4   status   v50

Five terminal codes show a message, all of them in the same shape:

    -2  "T_MSG_MATCH_027"        -20 "T_MSG_TOURNAMENT_014"
    -5  "T_MSG_MATCH_037"        -21 "T_MSG_MATCH_072"
    -6  "T_MSG_MATCH_053"        -31 sub_5E0D90(sub_603800(), 0)

They are guarded by `if (status != 0)`, i.e. a message only appears when the
status dword is non-zero.  That is why this packet needs the extra dword and
3006 does not.

The `status == 1 && code == -1` case is the success path into the room: it
takes interface slot 18 or 19 depending on `mode` and arms
`sub_784EB0(slot, 41, 1)`.

Everything else adjusts the filter radio
(`button_Filter_new` / `button_roomview_radio`):

    this+161 == 1 -> sub_714170(this, 5, 0, 1),  radio 0
    this+161 == 2 -> sub_713560(this, 9, 0, 1),  radio 2
    otherwise     -> sub_713B10(this, 1, 0, 1),  radio 1

See analysis/13_room_status.md
"""
import struct

ID_STATUS = 3006
ID_ERROR = 3008

STATUS_SIZE = 12
ERROR_SIZE = 16

#: Terminal message codes.  The value is the message resource the client loads.
MESSAGES = {
    ID_STATUS: {
        -20: 'T_MSG_TOURNAMENT_014',
        -21: 'T_MSG_MATCH_072',
        -31: '<sub_5E0D90(sub_603800(), 0)>',
    },
    ID_ERROR: {
        -2: 'T_MSG_MATCH_027',
        -5: 'T_MSG_MATCH_037',
        -6: 'T_MSG_MATCH_053',
        -20: 'T_MSG_TOURNAMENT_014',
        -21: 'T_MSG_MATCH_072',
        -31: '<sub_5E0D90(sub_603800(), 0)>',
    },
}

#: The `status` value that means "you are in".
STATUS_ENTERED = 1
#: The `code` that goes with it.
CODE_OK = -1

#: Room-view radio index the filter falls back to, keyed by this+161.
RADIO_FOR_TAB = {1: 0, 2: 2}


class Status(object):
    """3006 - mode, arg, code."""

    __slots__ = ('mode', 'arg', 'code')

    def __init__(self, mode=0, arg=0, code=0):
        self.mode, self.arg, self.code = mode, arg, code

    @property
    def message(self):
        """The message the client shows instead of acting, or None."""
        return MESSAGES[ID_STATUS].get(self.code)

    @property
    def view(self):
        """sub_805F10's argument: which room view the client switches to."""
        if self.code != 0:
            return None
        return 5 if self.mode == 1 else 0

    def __repr__(self):
        return 'Status(mode=%d, arg=%d, code=%d)' % (
            self.mode, self.arg, self.code)

    def __eq__(self, o):
        return (isinstance(o, Status)
                and (self.mode, self.arg, self.code)
                == (o.mode, o.arg, o.code))


class ErrorReport(object):
    """3008 - mode, arg, code, status."""

    __slots__ = ('mode', 'arg', 'code', 'status')

    def __init__(self, mode=0, arg=0, code=0, status=0):
        self.mode, self.arg, self.code, self.status = mode, arg, code, status

    @property
    def message(self):
        """The message shown when status != 0, or None."""
        if self.status == 0:
            return None
        return MESSAGES[ID_ERROR].get(self.code)

    @property
    def entered(self):
        """True for the success path into the room."""
        return self.status == STATUS_ENTERED and self.code == CODE_OK

    @property
    def radio(self):
        """Filter radio index, when this is neither a message nor an entry."""
        if self.message is not None or self.entered:
            return None
        return RADIO_FOR_TAB.get(self.status, 1)

    def __repr__(self):
        return 'ErrorReport(mode=%d, arg=%d, code=%d, status=%d)' % (
            self.mode, self.arg, self.code, self.status)

    def __eq__(self, o):
        return (isinstance(o, ErrorReport)
                and (self.mode, self.arg, self.code, self.status)
                == (o.mode, o.arg, o.code, o.status))


# `code` is signed - every terminal code is negative - so it packs as int32.
_STATUS = '<IIi'
_ERROR = '<IIiI'


def build_status(st):
    return struct.pack(_STATUS, st.mode, st.arg, st.code)


def parse_status(payload):
    if len(payload) < STATUS_SIZE:
        return None
    return Status(*struct.unpack_from(_STATUS, payload, 0))


def build_error(er):
    return struct.pack(_ERROR, er.mode, er.arg, er.code, er.status)


def parse_error(payload):
    if len(payload) < ERROR_SIZE:
        return None
    return ErrorReport(*struct.unpack_from(_ERROR, payload, 0))


def parse(packet_id, payload):
    if packet_id == ID_STATUS:
        return parse_status(payload)
    if packet_id == ID_ERROR:
        return parse_error(payload)
    return None


def describe(packet_id, payload):
    obj = parse(packet_id, payload)
    if obj is None:
        return 'unparsed %d (%d bytes)' % (packet_id, len(payload))
    if packet_id == ID_STATUS:
        if obj.message:
            return '3006 code=%d shows %s' % (obj.code, obj.message)
        if obj.view is not None:
            return '3006 mode=%d arg=%d -> view %d' % (
                obj.mode, obj.arg, obj.view)
        return '3006 mode=%d arg=%d code=%d' % (obj.mode, obj.arg, obj.code)
    if obj.message:
        return '3008 code=%d status=%d shows %s' % (
            obj.code, obj.status, obj.message)
    if obj.entered:
        return '3008 entered (mode=%d arg=%d)' % (obj.mode, obj.arg)
    return '3008 mode=%d arg=%d code=%d status=%d -> radio %s' % (
        obj.mode, obj.arg, obj.code, obj.status, obj.radio)
