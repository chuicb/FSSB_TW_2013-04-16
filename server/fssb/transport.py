# -*- coding: utf-8 -*-
"""TCP server: handshake state machine + framed packet pump.

One `Connection` per client.  The protocol has three phases:

    CONNECTED   coder in bare mode; expect #10 from the client
    HANDSHAKING we replied #11; expect #12 back
    GAME        coder switched to framed mode; every frame is a game packet

The state machine is deliberately boring: no threading, no locks, just
`asyncio` streams and a StrictFramer that owns the read buffer.
"""
import asyncio
import logging
import struct

from . import codec, ids, schemas
from .coder import BareCoder, ServerCoder
from .packet import build_game_packet, parse_game_packet

log = logging.getLogger('fssb.conn')

# Fixed key pair used by the reference server.  Any 32-bit value works; the
# client XORs the same constants and hands the result to InitializeInstance.
DEFAULT_SKEY = 0x11223344
DEFAULT_CKEY = 0x55667788


class ProtocolError(Exception):
    pass


class StrictFramer(object):
    """Splits a byte stream into frames.

    Two modes, switched by `set_coder`.  It never guesses: if the announced
    length is impossible it raises, because a desynchronised stream cannot be
    recovered by skipping bytes.
    """

    def __init__(self):
        self.buf = bytearray()
        self.coder = BareCoder()

    def set_coder(self, coder):
        """Install the framed coder at the end of the handshake.

        `frames()` yields lazily, so a client that pipelines #12 and its first
        game packet leaves those bytes in self.buf.  They are *framed* bytes
        already, so switching is safe as long as we do not discard them — the
        new coder simply parses whatever is buffered from here on.
        """
        self.coder = coder

    def feed(self, data):
        self.buf += data

    def _needed(self):
        if self.coder.framing:
            # the 8-byte header must be complete before the length is readable
            if len(self.buf) < 8:
                return None
            mask = self.coder.k_dec['w2']
            # ★ C->S length lives in B7 (lo) / B4 (hi); B2 is part of the tag.
            #   The S->C *encode* path uses B2/B4, and GetPacketLen mirrors that
            #   because the client only ever measures inbound frames.  As a
            #   server we must use the C->S layout here.
            ln = ((self.buf[7] | (self.buf[4] << 8)) ^ mask) & 0xffff
            if ln > 0x8000:
                raise ProtocolError('implausible frame length %d' % ln)
            return ln + 8
        return BareCoder.frame_len(self.buf)

    def frames(self):
        """Yield (num, body) for every complete frame currently buffered.

        Note: this is a generator, so the caller may change state (including
        the coder) between yields.  Each iteration re-evaluates progress from
        scratch, which keeps pipelined handshake+game bytes correct.
        """
        while True:
            need = self._needed()
            if need is None or len(self.buf) < need:
                return
            frame = bytes(self.buf[:need])
            del self.buf[:need]
            if self.coder.framing:
                got = self.coder.decode(frame)
                if got is None:
                    raise ProtocolError('frame failed tag/len validation')
                yield got
            else:
                yield BareCoder.decode(frame)


class Connection(object):
    """Protocol state machine for one client."""

    def __init__(self, reader, writer, skey=DEFAULT_SKEY, ckey=DEFAULT_CKEY,
                 handlers=None, on_ready=None):
        self.reader = reader
        self.writer = writer
        self.skey = skey
        self.ckey = ckey
        self.framer = StrictFramer()
        self.state = 'CONNECTED'
        self.peer = writer.get_extra_info('peername')
        self.handlers = handlers or {}
        self.game_id = None
        self.player_name = 'Player'
        #: Set by lobby/session.py once 6167/7415 arrive (analysis/10).
        self.lobby_entry = None
        self.room_list_ack = None
        self.on_ready = on_ready  # callable(conn), invoked after the handshake
        self.stats = {'frames_in': 0, 'frames_out': 0, 'packets_in': 0,
                      'packets_out': 0, 'unknown': 0}

    # ---------------------------------------------------------------- output
    def _write(self, num, body):
        self.writer.write(self.framer.coder.encode(num, body))
        self.stats['frames_out'] += 1

    def send_packet(self, pid, payload=b''):
        """Send a game-layer packet (adds the 5-byte header)."""
        pkt = build_game_packet(pid, payload)
        self._write(ids.CHANNEL_GAME, pkt)
        self.stats['packets_out'] += 1

    def send_fields(self, pid, values, variant='plain'):
        """Send a packet whose payload is built from the schema table.

        Raises SchemaError when the id has no usable schema, so a typo cannot
        silently emit an empty packet.
        """
        self.send_packet(pid, codec.encode(pid, values, variant))

    # --------------------------------------------------------------- handshake
    def _on_connect_request(self, body):
        if self.state != 'CONNECTED':
            raise ProtocolError('got #10 while in state %s' % self.state)
        if body:
            log.warning('%s: #10 carried %d unexpected bytes', self.peer, len(body))
        # #11: 16+ bytes, skey at [3..6], ckey at [7..10], each XORed with a
        # fixed constant.  Everything else is unused; zero-fill it.
        reply = bytearray(16)
        struct.pack_into('<I', reply, 3, self.skey ^ 0x4538A4F9)
        struct.pack_into('<I', reply, 7, self.ckey ^ 0x177F4ED2)
        log.info('%s: #10 received, sending #11 (skey=%08X ckey=%08X)',
                 self.peer, self.skey, self.ckey)
        self._write(ids.KEY_EXCHANGE, bytes(reply))
        self.state = 'HANDSHAKING'

    def _on_key_confirm(self, body):
        if self.state != 'HANDSHAKING':
            raise ProtocolError('got #12 while in state %s' % self.state)
        self.framer.set_coder(ServerCoder(self.skey, self.ckey))
        self.state = 'GAME'
        log.info('%s: handshake complete, entering framed mode', self.peer)
        if self.on_ready is not None:
            try:
                self.on_ready(self)
            except Exception:
                log.exception('%s: on_ready failed', self.peer)

    # ------------------------------------------------------------ game packets
    def _on_game_frame(self, body):
        pkt = parse_game_packet(body)
        if pkt is None:
            raise ProtocolError('malformed game packet (%d bytes)' % len(body))
        self.stats['packets_in'] += 1
        handler = self.handlers.get(pkt.id)
        if handler is None:
            self.stats['unknown'] += 1
            # we do not act on it, but validate when a schema exists: a size
            # mismatch means our table is wrong, which is worth knowing early
            if pkt.id in schemas.INCOMING:
                if not codec.decode_ok(pkt.id, pkt.payload, incoming=True):
                    log.debug('%s: id=%d payload does not match schema (%d bytes)',
                              self.peer, pkt.id, len(pkt.payload))
            else:
                log.debug('%s: unhandled packet id=%d (%d bytes)',
                          self.peer, pkt.id, len(pkt.payload))
            return
        handler(self, pkt)

    def on_frame(self, num, body):
        self.stats['frames_in'] += 1
        if num == ids.TCP_CONNECT:
            self._on_connect_request(body)
        elif num == ids.KEY_CONFIRM:
            self._on_key_confirm(body)
        elif num == ids.KEY_EXCHANGE:
            raise ProtocolError('client sent #11; direction reversed')
        elif num == ids.CHANNEL_GAME:
            # ★ `state` tracks the application phase (GAME / AWAIT_LOGIN / ...);
            #   what matters for framing is that the coder is switched on.
            if not self.framer.coder.framing:
                raise ProtocolError('game frame before the key exchange')
            self._on_game_frame(body)
        else:
            log.warning('%s: unexpected transport num %d (%d bytes)',
                        self.peer, num, len(body))

    # ------------------------------------------------------------------- loop
    async def run(self):
        try:
            while True:
                data = await self.reader.read(0x8000)
                if not data:
                    break
                self.framer.feed(data)
                for num, body in self.framer.frames():
                    self.on_frame(num, body)
                await self.writer.drain()
        except ProtocolError as exc:
            log.warning('%s: %s', self.peer, exc)
        except (ConnectionResetError, BrokenPipeError):
            pass
        finally:
            log.info('%s: closed after %s', self.peer, self.stats)
            self.writer.close()


async def serve(host='0.0.0.0', port=10001, handlers=None, skey=DEFAULT_SKEY,
                ckey=DEFAULT_CKEY, on_ready=None):
    """Start the listener.  Returns the asyncio Server."""
    handlers = handlers or {}

    async def on_client(reader, writer):
        conn = Connection(reader, writer, skey=skey, ckey=ckey,
                          handlers=handlers, on_ready=on_ready)
        log.info('client connected: %s', conn.peer)
        await conn.run()

    server = await asyncio.start_server(on_client, host, port)
    addrs = ', '.join('%s:%s' % s.getsockname()[:2] for s in server.sockets)
    log.info('listening on %s', addrs)
    return server
