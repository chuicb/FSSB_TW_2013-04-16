#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FSSB TW server entry point.

    python3 server/main.py                    # 0.0.0.0:10001
    python3 server/main.py --port 10001 -v
    python3 server/main.py --record cap.bin   # dump raw client bytes

Options are deliberately few: the protocol is the interesting part, not the
CLI.  Point the client at this host by editing Option.ini:

    [GAME]
    IP=<this host>
    PORT=10001
"""
import argparse
import asyncio
import logging
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fssb.transport import serve, DEFAULT_SKEY, DEFAULT_CKEY
from lobby import build_handler_map, on_ready


def main():
    ap = argparse.ArgumentParser(description='FSSB TW protocol server')
    ap.add_argument('--host', default='0.0.0.0')
    ap.add_argument('--port', type=int, default=10001)
    ap.add_argument('--skey', type=lambda s: int(s, 0), default=DEFAULT_SKEY,
                    help='server key (any 32-bit value)')
    ap.add_argument('--ckey', type=lambda s: int(s, 0), default=DEFAULT_CKEY,
                    help='client key (any 32-bit value)')
    ap.add_argument('-v', '--verbose', action='count', default=0)
    args = ap.parse_args()

    level = logging.WARNING
    if args.verbose == 1:
        level = logging.INFO
    elif args.verbose >= 2:
        level = logging.DEBUG
    logging.basicConfig(level=level,
                        format='%(asctime)s %(levelname)-7s %(name)-12s %(message)s',
                        datefmt='%H:%M:%S')

    handlers = build_handler_map()
    logging.getLogger('fssb').info('%d packet handlers registered', len(handlers))

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    srv = loop.run_until_complete(
        serve(args.host, args.port, handlers=handlers,
              skey=args.skey, ckey=args.ckey, on_ready=on_ready))
    try:
        loop.run_forever()
    except KeyboardInterrupt:
        print()
    finally:
        srv.close()
        loop.run_until_complete(srv.wait_closed())
    return 0


if __name__ == '__main__':
    sys.exit(main())
