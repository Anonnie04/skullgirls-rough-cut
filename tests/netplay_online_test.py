import asyncio
import os
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[1] / 'scripts'))
from netplay_host import Host
from netplay_lobby import Room
from netplay_listener import tls_context
from netplay_cert import certificate


async def main(executable, data, rematch=False, identity=None):
    host = Host()
    env = os.environ.copy()
    env.pop('ROUGH_CUT_TEST_ROOM', None)
    env.pop('ROUGH_CUT_TEST_TLS', None)
    context = None
    if identity:
        context = tls_context(*identity)
        env.update(ROUGH_CUT_CA_FILE=identity[0], ROUGH_CUT_TEST_TLS='localhost')
    server = await asyncio.start_server(host.handle, '127.0.0.1', 0, ssl=context)
    port = server.sockets[0].getsockname()[1]
    # Make the test room the second compatible listing. A spectator must
    # select its own room even when another host got there first.
    other = Room(b'OTHER-TEST-ROOM-01'.ljust(32, b'\0'), b'online-fixture-3')
    host.lobby.rooms[other.key] = other
    peers = []
    async def spawn(role):
        p = await asyncio.create_subprocess_exec(executable, data, '--online-peer', str(port), str(role),
            *(['rematch'] if rematch else []),
            env=env, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        peers.append(p)
        return p
    async def wait_until(predicate):
        async def waiting():
            while not predicate():
                for p in peers:
                    if p.returncode is not None:
                        raise RuntimeError((await p.stderr.read()).decode())
                await asyncio.sleep(.05)
        await asyncio.wait_for(waiting(), 60)
    try:
        await spawn(1)
        await wait_until(lambda: len(host.lobby.rooms) == 2)
        if rematch:
            # The accelerated first game can finish while a third process is
            # still starting. This scenario needs a spectator across both games.
            await spawn(3)
            await wait_until(lambda: any(m.role == 3 for r in host.lobby.rooms.values() for m in r.members))
        await spawn(2)
        await wait_until(lambda: any(r.phase == 2 for r in host.lobby.rooms.values()))
        if not rematch:
            await spawn(3)  # Late join: replays confirmed inputs from the initial seed.
        async def passed(p):
            line = await p.stdout.readline()
            if not line.startswith(b'ONLINE_PASS '):
                raise RuntimeError(f'{line!r} {(await p.stderr.read()).decode()}')
            return line
        lines = await asyncio.wait_for(asyncio.gather(*(passed(p) for p in peers)), 75)
        hashes = {line.split()[2] for line in lines}
        if len(hashes) != 1:
            raise RuntimeError('Player/spectator combat checksums differ: '+repr(lines))
        for p in peers:
            p.stdin.write(b'\n')
            await p.stdin.drain()
        await asyncio.wait_for(asyncio.gather(*(p.communicate() for p in peers)), 10)
        if any(p.returncode != 0 for p in peers):
            raise RuntimeError('An online peer failed to shut down')
        print('Two combat clients and a spectator converged '+('after confirmed results and a TLS rematch.' if rematch else 'at frame 300 with late joining and synchronized pause/resume.'))
    finally:
        for p in peers:
            if p.returncode is None:
                p.kill()
                await p.wait()
        server.close()
        await server.wait_closed()
        other.history.close()


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1], sys.argv[2]))
    with tempfile.TemporaryDirectory() as directory:
        asyncio.run(main(sys.argv[1], sys.argv[2], True, certificate(directory)))
