#!/usr/bin/env python3
"""Temporary Rough Cut frame relay; deliberately not the retail Steam protocol."""
import argparse
import asyncio
import math
import secrets
import struct
from netplay_lobby import LobbyHost
from netplay_listener import add_listener_options, listen

HELLO = struct.Struct('<4sBB2x32s16s8x')
WELCOME = struct.Struct('<4sBBBBII')
FRAME = struct.Struct('<I21s')


class Host:
    def __init__(self, timeout=30, max_rooms=32):
        self.rooms = {}
        self.timeout = timeout
        self.max_rooms = max_rooms
        self.lobby = LobbyHost(max_rooms)

    async def wait_for_partner(self, ready, reader, writer):
        # No frame may be consumed before pairing. Check for a closed connection
        # while waiting so an abandoned room does not occupy a slot for 30s.
        loop = asyncio.get_running_loop()
        deadline = loop.time()+self.timeout
        while not ready.is_set():
            remaining = deadline-loop.time()
            if remaining <= 0 or reader.at_eof() or writer.is_closing():
                return False
            try:
                await asyncio.wait_for(ready.wait(), min(.25, remaining))
            except asyncio.TimeoutError:
                continue
        return True

    async def handle(self, reader, writer):
        room = None
        peer = None
        try:
            raw = await asyncio.wait_for(reader.readexactly(HELLO.size), 5)
            magic, version, delay, key, build = HELLO.unpack(raw)
            if magic == b'SGTH' and version == 3:
                await self.lobby.handle(reader, writer, raw)
                return
            token = key.rstrip(b'\0')
            if (magic != b'SGTH' or version not in (1, 2) or delay >= 36
                    or len(token) < 16 or any(c not in b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-' for c in token)
                    or not build.rstrip(b'\0') or raw[6:8] != bytes(2) or raw[56:] != bytes(8)):
                return
            room = self.rooms.get(key)
            if room is None:
                if len(self.rooms) >= self.max_rooms:
                    return
                room = {'peers': [], 'build': build, 'version': version, 'ready': asyncio.Event(),
                        'closed': False, 'seed': secrets.randbits(32)}
                self.rooms[key] = room
            if room['closed'] or len(room['peers']) == 2 or room['build'] != build or room['version'] != version:
                room = None
                return
            peer = (reader, writer, delay)
            side = len(room['peers'])
            room['peers'].append(peer)
            if len(room['peers']) == 2:
                for i, (_, target, own_delay) in enumerate(room['peers']):
                    target.write(WELCOME.pack(b'SGOK', i, own_delay,
                                             room['peers'][1-i][2], 0, room['seed'], version))
                await asyncio.wait_for(asyncio.gather(*(p[1].drain() for p in room['peers'])), 5)
                room['ready'].set()
            if not await self.wait_for_partner(room['ready'], reader, writer) or room['closed']:
                return
            other = room['peers'][1-side][1]
            expected = delay
            while True:
                if version == 2:
                    prefix = await asyncio.wait_for(reader.readexactly(4), self.timeout)
                    length, = struct.unpack('<I', prefix)
                    if not 7 <= length <= 4135:
                        return
                    packet = await asyncio.wait_for(reader.readexactly(length), self.timeout)
                    other.write(prefix + packet)
                    await asyncio.wait_for(other.drain(), 5)
                    continue
                packet = await asyncio.wait_for(reader.readexactly(FRAME.size), self.timeout)
                frame, data = FRAME.unpack(packet)
                if frame != expected or data[20] > 1 or frame >= 0x7fffffff:
                    return
                expected += 1
                other.write(packet)
                await asyncio.wait_for(other.drain(), 5)
        except (asyncio.TimeoutError, asyncio.IncompleteReadError, ConnectionError, OSError):
            pass
        finally:
            if room is not None and peer is not None:
                room['closed'] = True
                room['ready'].set()
                if self.rooms.get(key) is room:
                    del self.rooms[key]
                for _, target, _ in room['peers']:
                    target.close()
            writer.close()
            try:
                await writer.wait_closed()
            except (ConnectionError, OSError):
                pass


async def main(args):
    host = Host(args.timeout, args.max_rooms)
    server = await listen(args, host.handle)
    print(f'Rough Cut temporary relay listening on {server.sockets[0].getsockname()}', flush=True)
    print('TLS enabled.' if args.cert else 'Unencrypted local connections only.', flush=True)
    async with server:
        await server.serve_forever()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    add_listener_options(parser)
    parser.add_argument('--bind', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=24517)
    parser.add_argument('--timeout', type=float, default=30)
    parser.add_argument('--max-rooms', type=int, default=32)
    options = parser.parse_args()
    if not math.isfinite(options.timeout) or options.timeout <= 0 or options.max_rooms <= 0 or not 0 <= options.port <= 65535:
        parser.error('timeout and max-rooms must be positive; port must be 0..65535')
    try:
        asyncio.run(main(options))
    except KeyboardInterrupt:
        pass
    except (ValueError, OSError) as error:
        parser.exit(1, f'Cannot start host on {options.bind}:{options.port}. {error}\n')
