"""Opt-in smoke test against a dedicated TLS host. Never starts a public listener."""
import argparse
import asyncio
import os
import secrets


async def match(host, port, primary, opponent, rematch=False, swap=False):
    env = dict(os.environ, ROUGH_CUT_TEST_TLS=host,
               ROUGH_CUT_TEST_ROOM='test-' + secrets.token_hex(12))
    peers = {}

    async def expect(role, event):
        peer = peers[role]
        line = (await peer.stdout.readline()).decode().strip()
        if not line:
            line = (await peer.stderr.read()).decode(errors='replace').strip()
        if not line or line.split()[0] != event:
            raise RuntimeError(f'Peer {role} expected {event}, got {line!r}')
        return line

    async def release(role):
        peers[role].stdin.write(b'\n')
        await peers[role].stdin.drain()

    async def join(role):
        await release(role)
        await expect(role, 'ONLINE_JOINED')

    try:
        for role in (1, 2, 3):
            command = opponent if role == (1 if swap else 2) else primary
            peers[role] = await asyncio.create_subprocess_exec(
                *command, '--online-peer', str(port), str(role), *(['rematch'] if rematch else []),
                env=env, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE)
        prepared = await asyncio.gather(*(expect(i, 'ONLINE_PREPARED') for i in peers))
        if len(set(prepared)) != 1:
            raise RuntimeError(f'Build or gameplay data mismatch: {prepared}')
        print('Build and gameplay data agree. Starting', 'rematch scenario' if rematch else 'late join')
        await join(1)
        if rematch:
            await join(3)
        await join(2)
        await expect(1, 'ONLINE_RUNNING')
        if not rematch:
            await join(3)
        results = await asyncio.gather(*(expect(i, 'ONLINE_PASS') for i in peers))
        if len({line.split()[2] for line in results}) != 1:
            raise RuntimeError(f'Combat checksums differ: {results}')
        for line in results:
            print(line)
        for role in peers:
            await release(role)
        if any(await asyncio.gather(*(p.wait() for p in peers.values()))):
            raise RuntimeError('A peer failed during shutdown')
    finally:
        for peer in peers.values():
            if peer.returncode is None:
                peer.kill()
        await asyncio.gather(*(p.wait() for p in peers.values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host', help='DNS name on the TLS certificate')
    parser.add_argument('port', type=int)
    parser.add_argument('executable', help='netplay-moves-test executable')
    parser.add_argument('data', help='gameplay archive directory')
    parser.add_argument('--opponent', nargs=2, metavar=('EXECUTABLE', 'DATA'),
                        help='second build and its native data path, e.g. a Windows EXE under WSL')
    parser.add_argument('--swap', action='store_true', help='give the opponent the first seat')
    parser.add_argument('--rematch', action='store_true', help='play through results into the next match')
    args = parser.parse_args()
    primary = (args.executable, args.data)
    asyncio.run(asyncio.wait_for(match(args.host, args.port, primary, args.opponent or primary,
                                       args.rematch, args.swap), 240))
