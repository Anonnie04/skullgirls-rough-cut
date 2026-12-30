import asyncio
import os
import tempfile
from netplay_cert import certificate
import importlib.util
from pathlib import Path
import struct
import sys
import unittest
sys.path.insert(0, str(Path(__file__).parents[1] / 'scripts'))

spec = importlib.util.spec_from_file_location('netplay_host', Path(__file__).parents[1] / 'scripts/netplay_host.py')
host_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(host_module)
from netplay_listener import tls_context
PEER = sys.argv.pop() if len(sys.argv) > 1 and sys.argv[-1].endswith(('.exe', 'netplay-tcp-peer')) else None


class RelayTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.host = host_module.Host(timeout=2, max_rooms=2)
        self.server = await asyncio.start_server(self.host.handle, '127.0.0.1', 0)
        self.port = self.server.sockets[0].getsockname()[1]
        self.writers = []

    async def asyncTearDown(self):
        for writer in self.writers:
            writer.close()
            await writer.wait_closed()
        self.server.close()
        await self.server.wait_closed()
        await asyncio.sleep(.02)

    async def connect(self, token=b'1234567890123456', build=b'fixture-v1', delay=0, version=1):
        reader, writer = await asyncio.open_connection('127.0.0.1', self.port)
        self.writers.append(writer)
        # Deliberately fragment the hello to exercise TCP stream framing.
        hello = host_module.HELLO.pack(b'SGTH', version, delay, token, build)
        writer.write(hello[:7])
        await writer.drain()
        writer.write(hello[7:])
        await writer.drain()
        return reader, writer

    async def read(self, reader, size):
        return await asyncio.wait_for(reader.readexactly(size), 3)

    async def test_relay_validation_and_room_reuse(self):
        a, aw = await self.connect(delay=2)
        wrong, _ = await self.connect(build=b'wrong-build')
        self.assertEqual(await asyncio.wait_for(wrong.read(), 3), b'')
        b, bw = await self.connect(delay=4)
        wa = host_module.WELCOME.unpack(await self.read(a, 16))
        wb = host_module.WELCOME.unpack(await self.read(b, 16))
        self.assertEqual(wa[1:4], (0, 2, 4))
        self.assertEqual(wb[1:4], (1, 4, 2))
        self.assertEqual(wa[5], wb[5])
        full, _ = await self.connect()
        self.assertEqual(await asyncio.wait_for(full.read(), 3), b'')
        packet = host_module.FRAME.pack(2, bytes(range(20)) + b'\1')
        aw.write(packet[:3]); await aw.drain()
        aw.write(packet[3:] + host_module.FRAME.pack(3, bytes(21))); await aw.drain()
        self.assertEqual(await self.read(b, 50), packet + host_module.FRAME.pack(3, bytes(21)))
        bw.write(host_module.FRAME.pack(5, bytes(21))); await bw.drain()  # expected 4
        self.assertEqual(await asyncio.wait_for(a.read(), 3), b'')
        self.assertEqual(await asyncio.wait_for(b.read(), 3), b'')
        await asyncio.sleep(.02)
        self.assertEqual(self.host.rooms, {})
        c, _ = await self.connect()
        d, _ = await self.connect()
        self.assertEqual((await self.read(c, 16))[:4], b'SGOK')
        await self.read(d, 16)

    async def test_abandoned_waiting_room_released(self):
        self.host.timeout = 30
        _, writer = await self.connect()
        # A rejected second hello proves the first room has been registered.
        wrong, _ = await self.connect(build=b'wrong-build')
        self.assertEqual(await asyncio.wait_for(wrong.read(), 2), b'')
        self.assertEqual(len(self.host.rooms), 1)
        writer.close()
        await writer.wait_closed()
        async def released():
            while self.host.rooms:
                await asyncio.sleep(.02)
        await asyncio.wait_for(released(), 2)

    async def test_invalid_and_wait_timeout(self):
        for token, delay in [(b'short', 0), (b'1234567890123456', 36)]:
            reader, _ = await self.connect(token=token, delay=delay)
            self.assertEqual(await asyncio.wait_for(reader.read(), 3), b'')
        self.host.timeout = .05
        reader, _ = await self.connect()
        self.assertEqual(await asyncio.wait_for(reader.read(), 3), b'')
        self.assertEqual(self.host.rooms, {})

    @unittest.skipUnless(PEER, 'C++ peer executable not supplied')
    async def test_two_live_ggpo_processes(self):
        await self.live_peers(False)

    @unittest.skipUnless(PEER, 'C++ peer executable not supplied')
    async def test_two_live_original_protocol_processes(self):
        await self.live_peers(True)

    @unittest.skipUnless(PEER, 'C++ peer executable not supplied')
    async def test_live_lobby_browser(self):
        proc = await asyncio.create_subprocess_exec(
            PEER, str(self.port), 'browser_test_room', '0', 'browser',
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        try:
            output, error = await asyncio.wait_for(proc.communicate(), 10)
            self.assertEqual(proc.returncode, 0, error.decode())
            self.assertEqual(output.strip(), b'PASS browser')
        finally:
            if proc.returncode is None:
                proc.kill()
                await proc.wait()

    async def test_packet_relay_and_version_isolation(self):
        a, aw = await self.connect(version=2)
        wrong, _ = await self.connect(version=1)
        self.assertEqual(await asyncio.wait_for(wrong.read(), 3), b'')
        b, bw = await self.connect(version=2)
        self.assertEqual(host_module.WELCOME.unpack(await self.read(a, 16))[-1], 2)
        await self.read(b, 16)
        packet = struct.pack('<I', 11) + bytes(range(11))
        aw.write(packet[:2]); await aw.drain()
        aw.write(packet[2:] + packet); await aw.drain()
        self.assertEqual(await self.read(b, len(packet)*2), packet*2)
        bw.write(struct.pack('<I', 4136)); await bw.drain()
        self.assertEqual(await asyncio.wait_for(a.read(), 3), b'')

    @unittest.skipUnless(PEER, 'C++ peer executable not supplied')
    async def test_tls_pair_and_reject_wrong_name_or_untrusted_cert(self):
        with tempfile.TemporaryDirectory() as directory:
            cert, key = certificate(directory)
            self.server.close()
            await self.server.wait_closed()
            self.server = await asyncio.start_server(self.host.handle, '127.0.0.1', 0, ssl=tls_context(cert, key))
            self.port = self.server.sockets[0].getsockname()[1]
            env = dict(os.environ, ROUGH_CUT_TEST_TLS='localhost', ROUGH_CUT_CA_FILE=cert)
            for host, trust in [('127.0.0.1', cert), ('localhost', '')]:
                p = await asyncio.create_subprocess_exec(PEER, str(self.port), 'untrusted_test_room', '0',
                    env=dict(env, ROUGH_CUT_TEST_TLS=host, ROUGH_CUT_CA_FILE=trust),
                    stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
                _, error = await asyncio.wait_for(p.communicate(), 12)
                self.assertNotEqual(p.returncode, 0)
                self.assertRegex(error.decode(), 'certificate|TLS')
                self.assertFalse(self.host.rooms)
            await self.live_peers(False, env)
            await self.live_peers(True, env)

    async def live_peers(self, original, env=None):
        self.host.timeout = 15
        peers = []
        try:
            for delay in (0, 3):
                peers.append(await asyncio.create_subprocess_exec(PEER, str(self.port), 'live_test_room_123456', str(delay), *(['original'] if original else []),
                    env=env, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE))
            lines = await asyncio.wait_for(asyncio.gather(*(p.stdout.readline() for p in peers)), 20)
            for p, line in zip(peers, lines):
                if not line.startswith(b'PASS '):
                    detail = (await asyncio.wait_for(p.stderr.read(), 2)).decode()
                    self.fail(f'Live peer failed: {line!r} {detail}')
            self.assertEqual(lines[0].split()[2], lines[1].split()[2])
            self.assertGreater(sum(int(line.split()[3]) for line in lines), 0)
            for p in peers:
                p.stdin.write(b'\n')
                await p.stdin.drain()
            results = await asyncio.wait_for(asyncio.gather(*(p.communicate() for p in peers)), 3)
            for p, (_, stderr) in zip(peers, results):
                self.assertEqual(p.returncode, 0, stderr.decode())
        finally:
            for p in peers:
                if p.returncode is None:
                    p.kill()
                    await p.wait()


if __name__ == '__main__':
    unittest.main()
