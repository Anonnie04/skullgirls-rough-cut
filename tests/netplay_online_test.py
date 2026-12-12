import asyncio
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[1] / 'scripts'))
from netplay_host import Host


async def main(executable, data, rematch=False):
    host = Host()
    server = await asyncio.start_server(host.handle, '127.0.0.1', 0)
    port = server.sockets[0].getsockname()[1]
    peers = []
    async def spawn(role):
        p = await asyncio.create_subprocess_exec(executable, data, '--online-peer', str(port), str(role),
            *(['rematch'] if rematch else []),
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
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
        await wait_until(lambda: bool(host.lobby.rooms))
        await spawn(2)
        await wait_until(lambda: any(r.phase == 2 for r in host.lobby.rooms.values()))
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
        print('Two real combat processes and a late spectator converged '+('after confirmed results and a rematch.' if rematch else 'at frame 300, including synchronized pause/resume.'))
    finally:
        for p in peers:
            if p.returncode is None:
                p.kill()
                await p.wait()
        server.close()
        await server.wait_closed()


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1], sys.argv[2]))
    asyncio.run(main(sys.argv[1], sys.argv[2], True))
