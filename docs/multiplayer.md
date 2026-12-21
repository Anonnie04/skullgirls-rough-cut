# Steam-free multiplayer

The portable game now exposes **Versus → Lobby Play** and **Versus → Quick
Match**. It uses the temporary host for lobbies and a relay, with the recovered
GGPO packet functions and rollback callbacks on each playing client. Steam is
not initialized or required. Steam invitations, friends, identities, platform
rankings and achievements are outside this implementation.

## Hosting over the Internet

Use the updated Linux or Windows host. Give the server a reachable DNS name
and obtain a TLS certificate for that name. Let the host process read the PEM
full chain and the matching unencrypted PEM key. Keep the key private.
Run one of these commands from the extracted host directory.

```bash
./start-host.sh --bind 0.0.0.0 --cert /etc/rough-cut/fullchain.pem --key /etc/rough-cut/privkey.pem
```

```powershell
.\skullgirls-rough-cut-host.exe --bind 0.0.0.0 --cert C:\RoughCut\fullchain.pem --key C:\RoughCut\privkey.pem
```

The source equivalent is `python scripts/netplay_host.py --bind 0.0.0.0 --cert fullchain.pem --key privkey.pem`.
Confirm the startup log says **TLS enabled**. Allow inbound TCP on port
**24517** (or your chosen `--port`). If the server is behind NAT, forward that
port or use a publicly reachable machine. The host leaves router and firewall
settings unchanged. Restart it when you replace or renew certificates.

In **Versus → Lobby Play**, type the exact certificate name, such as
`play.example.org`, without a URL prefix. All players and spectators need
the same game build and matching gameplay archives. The **F3** key cycles modes.

| Connection mode | Behavior |
| --- | --- |
| Auto | Uses TLS except for the literal local address `127.0.0.1` |
| TLS required | Always verifies the certificate and server identity, including on loopback |
| Trusted LAN | Explicitly unencrypted, limited to private IPv4 or loopback addresses |

TLS covers the connection from each client to the relay, including the hello,
room code, chat and match inputs. A failed TLS handshake never retries in
plaintext. Use a trusted relay because it processes these messages. Compatible
clients can browse room codes. For a private group, restrict who can connect
to the listener. For a private CA, obtain the public CA certificate from the
operator through a trusted channel and set `ROUGH_CUT_CA_FILE` to its absolute
PEM path before launching the game. Never send the server key to players.

## Playing

1. Connect to a running server or start a same-computer relay with
   **Start Temporary Multiplayer Host.cmd** or `python scripts/netplay_host.py`
   (Python 3.10 or newer). The standalone host packages include Python.
2. Launch the updated Windows executable or Linux AppImage, then choose
   **Versus → Lobby Play**.
3. Enter the server name or IPv4 address, port (default **24517**), a room code of 16–32
   letters/digits/hyphens/underscores, and your display name. Up/Down selects a
   field; Backspace edits it. Choose **Create Lobby** on one client and **Join
   Lobby** on the other. Defaults work for two clients on the same computer.
4. Choose **Choose Team / Stage**, then **Choose Assists** if wanted. Each
   player selects their own one-, two- or three-character team and palettes.
   Player one chooses the stage. Player one's Game Settings supply the time
   limit and solo/team round counts; the lobby displays those rules to both.
5. Both players choose **Ready / Rematch**. A selection change cancels both
   ready checks. The game loads the agreed assets and starts only after both
   clients finish loading and the recovered five-round peer handshake succeeds.

For an unencrypted private LAN only, use
`python scripts/netplay_host.py --bind 0.0.0.0 --allow-insecure-lan` and choose
**Trusted LAN** on each client. Do not forward this listener to the Internet.

**Quick Match** pairs compatible clients waiting on the same host. **Browse
Lobbies** shows compatible rooms and their current status. Press **Enter** to
join the selected room, **S** to watch, or **R** to refresh. Neither action
requires you to type a room code. Browsing never takes a seat, even when the
code on the connection screen matches an existing room. Room codes are visible
to compatible browsers.
An occupied room places joining players in the challenger queue. **Spectate
Lobby** joins without taking a playing seat. Rooms support two players and up
to eight queued challengers/spectators, and the host supports 32 rooms by default.

## Controls and match flow

The local keyboard layout is the same regardless of your assigned player:
arrow keys move, A/S/D are punches, and Z/X/C are kicks. The first connected
controller controls your assigned player. Your second keyboard/controller does
not control the remote opponent. Tags, assists, throws and other combat commands
use the existing game combinations. Controller focus/disconnect handling releases
local inputs and requests a synchronized pause.

- **Enter / controller Start:** synchronized pause or resume.
- **F1:** control reminder.
- **F2:** command lists. Reading them does not pause the match; pause first if needed.
- **Escape:** return to the lobby. A spectator leaves the lobby instead.

Training resets, recording, dummy controls, invulnerability and slow motion do
not apply to online matches. Damage, team reserves, timeouts, KOs and round wins
use the competitive rules. Further rounds start automatically after the result
presentation. At the end of the match both peers must confirm the same result
before the lobby offers rematches. Both players ready again to rematch, or use
**Return to Lobby / Next Challenger** to rotate a waiting challenger in; the
latest winner stays. The lobby shows each player's wins and input delay plus
your round-trip time to the host. During combat the peer latency includes the
relay path to your opponent. Chat is available in the lobby.

Voice-language/alternate preferences are shared separately from combat inputs.
The existing opponent-voice setting decides whether to honor the opponent's
choice. Announcers and combat sound play normally, while rollback and spectator
fast-forward suppress repeated playback.

## Spectators and connection handling

Spectators receive the agreed teams, rules, stage and seed plus both players'
confirmed inputs. A late join replays from the initial state and catches up,
then follows live input without prediction. It never receives saved-state
pointers, resource addresses or game assets. Slow spectators have independent
bounded queues and can be disconnected without stalling players. Long input
histories spill to a temporary file instead of growing server RAM indefinitely;
the file is closed when the room is removed.

Lobby connections send heartbeats. A missing player stops the active match,
returns remaining clients to the lobby, and promotes a waiting challenger.
Leaving or a mismatch clears the old session and its queued packets. Match
epochs keep packets from a previous game from entering a rematch. A failed
connection or asset load is reported on the online screen and can be retried.
Reconnect begins a new match, rather than restoring an abandoned fight.
Press Escape during loading to cancel. Loading has a 90-second deadline.
The host allows 35 seconds for the peer handshake and first inputs. If confirmed
inputs stop advancing for 30 seconds, or one result stays unconfirmed for
30 seconds, the host returns connected players to the lobby. A spectator joining
after the result waits for the next match.

If a connection fails, check the displayed reason. A duplicate room code means
you can join the existing lobby or create one with another code. A build mismatch
requires both players to use the same game build and gameplay archives. Earlier
hosts may report only a generic handshake failure.

## Compatibility and validation

Clients compare a build signature derived from the simulation sources and a
fingerprint of gameplay archives before entering the same room. The host does
not distribute assets. Shared rules, team members, palettes, assists, stage,
input delays and RNG seed are fixed for each match. Gamepad/keyboard input is
normalized outside the saved simulation state into an explicitly versioned
recomp mapping within the recovered 21-byte record. This mapping is not a claim
of retail input-field or Steam protocol interoperability.

Every 60 confirmed frames, clients compare logical combat checksums through the
host. Predicted checksums cannot be sent; rollback replaces them before they
become eligible. Checksums cover input history, RNG, fighters and script state,
health/meter, team actions, effects, round/clock state and synchronized controls.
They exclude raw pointers, object padding and local graphics/audio resources.
A mismatch stops the match and identifies its frame.

Validation in this workspace includes two separate real combat processes and a
late spectator agreeing on the same frame-300 checksum with synchronized pause
and resume; a full timeout/result/rematch cycle with the spectator staying
connected and matching the new game's checksum; 1,000-frame combat convergence
under packet loss/reordering/duplicates;
packet byte vectors and lifecycle checks; lobby/result/rematch/queue/compatibility
tests and local-versus/controller regressions.

An automated Windows player, Ubuntu 22.04 player and Linux spectator agreed
on the match and rematch checksums with both packaged hosts. These runs used
Windows and WSL2 on one computer. Each client’s TLS stream traveled through
a temporary public WebSocket tunnel via London. This exercises an Internet
route. Direct inbound TCP through a router, independent player networks
and the full roster still need separate testing. A lost TCP packet can delay
all later packets until it is retransmitted.

Windows CMake builds fetch a pinned libcurl source archive and use Schannel.
Linux builds use the system libcurl development package. The TLS tests use
the OpenSSL command line to create temporary certificates. On Windows the
tests can use the copy bundled with Git for Windows.

Build the game and focused checks on Windows:

```powershell
cmake -S . -B build-netplay-host
cmake --build build-netplay-host --config Release --target skullgirls-main-menu netplay-test netplay-protocol-test netplay-lobby-client-test netplay-tcp-peer netplay-moves-test versus-moves-test controller-moves-test -- /m:1 /nr:false
ctest --test-dir build-netplay-host -C Release -R "^(netplay|netplay-protocol|netplay-host|netplay-lobby|netplay-lobby-client|netplay-online|netplay-moves|versus-moves|controller-moves)$" --output-on-failure
```

### Testing an Internet host

Run `tests/netplay_internet_test.py` against a dedicated TLS test host you
control. It creates a temporary room visible in the host's browser. It checks
real build and gameplay fingerprints and runs two automated players and a
spectator at a target of 60 ticks per second. It compares all three checksums
at frame 300 for late joining or frame 120 of the second match for a rematch.
The player output includes a peer round-trip sample in milliseconds and
the rollback count. Each run has a fresh seed, so compare within a single run.

For example, from WSL2 with both test executables built, replace the host
and paths below. Use a Windows-native data path for the Windows executable.
WSLENV passes the test settings and translates a private CA path if set.

```bash
export WSLENV="ROUGH_CUT_TEST_TLS:ROUGH_CUT_TEST_ROOM:ROUGH_CUT_CA_FILE/p${WSLENV:+:$WSLENV}"
python3 tests/netplay_internet_test.py play.example.org 24517 \
  ./build-linux/netplay-moves-test ./runtime/data02 \
  --opponent ./build-netplay-host/Release/netplay-moves-test.exe 'F:/Steam/skullgirls-decomp/runtime/data02'
```

Repeat with `--rematch --swap` to reverse the seats and keep the spectator
through the first game's result. Omit `--opponent` to use the same build for
both players. Normal CTest runs stay local.

The game build updates the portable executable in `runtime`. Host code lives in
`scripts/netplay_host.py` and `scripts/netplay_lobby.py`; neither imports Steam.
The earlier relay protocols remain available for low-level development tests.

## Lobby protocol reference

TLS listeners require a TLS 1.2 or newer handshake before processing game data.
Version 3 retains the 64-byte `SGTH` hello from the development relay. Byte 6
selects create (1), join/queue (2), spectate (3), quick match (4), or browse (5).
The build/data fingerprint occupies the 16-byte compatibility field. The host
returns the 16-byte `SGOK` welcome immediately. Side 255 indicates a spectator,
queued player or browser. A declined valid request gets a 16-byte `SGNO`
response (`<4sB7xI`, reason byte, version 3). Codes 1–5 mean missing room,
host at capacity, duplicate code, incompatible build/data and full lobby,
respectively. Malformed handshakes still close without a response.
Lobby updates later assign/promote playing seats. All control
messages are a little-endian uint32 length followed by a one-byte kind and its
payload. The maximum length is 65,536 bytes.

| Kind | Responsibility |
| --- | --- |
| 1 | Server lobby state: epoch, seat/role/phase, readiness, delays, queue/spectator counts, scores and names |
| 2 | Display name |
| 3 | Team/palette/assist/stage/rule proposal; server broadcasts the sender's playing side |
| 4 | Ready consent |
| 5 | Agreed match: epoch/seed, delays, rules, stage and both teams |
| 6 / 7 | Loaded acknowledgement / server start barrier |
| 8 | Epoch plus the recovered original peer packet |
| 9 | Epoch, delayed local frame and 21-byte input for the spectator history |
| 10 | Epoch, first frame, count and confirmed 42-byte input pairs |
| 11 | Epoch, confirmed state frame and logical checksum |
| 12 | Epoch, confirmed result frame, winning side/draw and match completion |
| 13 | Return to lobby / rotate challenger |
| 14 | Lobby chat |
| 15 | Heartbeat/ping echo |
| 16 / 17 | Notice / stop and clear the active match |
| 19 | Compatible room listing |
| 21 | Per-character opponent voice preferences |

Room listings contain up to 255 compatible rooms per response. A seat change
advances the epoch, so duplicate rotation requests from the old lineup are
ignored. After a stop the host sends the current seat assignments, selections
and voice preferences again.

`TEAM`, `PROPOSAL`, `MATCH` and `STATE` in `scripts/netplay_lobby.py` define the
fixed layouts, mirrored by bounded readers/writers in `src/netplay_lobby.cpp`.
The team record is 13 bytes (count, three roster indices, three uint16 palette
indices and three assist choices); a proposal is 81 bytes and a match agreement
is 104 bytes. Strings have fixed zero-padded ASCII storage. Original peer packet
fields inside kind 8 retain their recovered big-endian byte order. This lobby
envelope is specific to the recomp and is separate from the retail Steam wire.
