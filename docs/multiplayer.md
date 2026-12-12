# Steam-free multiplayer

The portable game now exposes **Versus → Lobby Play** and **Versus → Quick
Match**. It uses the temporary host for lobbies and a relay, with the recovered
GGPO packet functions and rollback callbacks on each playing client. Steam is
not initialized or required. Steam invitations, friends, identities, platform
rankings and achievements are outside this implementation.

## Playing

1. Start **Start Temporary Multiplayer Host.cmd** on the host computer. Python
   3.10 or newer is required there. From a terminal, the equivalent is:
   `python scripts/netplay_host.py`.
2. Launch the updated `runtime/skullgirls-main-menu.exe`, then choose
   **Versus → Lobby Play**.
3. Enter the server IPv4 address, port (default **24517**), a room code of 16–32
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

On a LAN, start the host with `python scripts/netplay_host.py --bind 0.0.0.0` and
use that computer's LAN IPv4 address on each client. The host does not configure
firewalls or routers. Traffic is unencrypted; run it on localhost or a trusted
network. The service binds only to localhost unless a different address is
explicitly supplied.

**Quick Match** pairs compatible clients waiting on the same host. **Browse
Lobbies** lists compatible rooms; Enter joins the selected room and R refreshes.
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
latest winner stays. Chat is available in the lobby.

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
tests; and local-versus/controller regressions. The checks exercise their fixtures,
not every possible character/team interaction. Windows was built and exercised;
the shared Linux integration and SDL2 controller backend need execution on Linux
before claiming cross-platform determinism. TCP is reliable but can stall all
later packets behind a lost packet, so this temporary relay retains that latency
tradeoff.

Build the game and focused checks on Windows:

```powershell
cmake -S . -B build-netplay-host
cmake --build build-netplay-host --config Release --target skullgirls-main-menu netplay-test netplay-protocol-test netplay-lobby-client-test netplay-tcp-peer netplay-moves-test versus-moves-test controller-moves-test -- /m:1 /nr:false
ctest --test-dir build-netplay-host -C Release -R "^(netplay|netplay-protocol|netplay-host|netplay-lobby|netplay-lobby-client|netplay-online|netplay-moves|versus-moves|controller-moves)$" --output-on-failure
```

The game build updates the portable executable in `runtime`. Host code lives in
`scripts/netplay_host.py` and `scripts/netplay_lobby.py`; neither imports Steam.
The earlier relay protocols remain available for low-level development tests.

## Lobby protocol reference

Version 3 retains the 64-byte `SGTH` hello from the development relay. Byte 6
selects create (1), join/queue (2), spectate (3), quick match (4), or browse (5).
The build/data fingerprint occupies the 16-byte compatibility field. The host
returns the 16-byte `SGOK` welcome immediately; side 255 indicates a spectator
or queued player. Lobby updates later assign/promote playing seats. All control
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

`TEAM`, `PROPOSAL`, `MATCH` and `STATE` in `scripts/netplay_lobby.py` define the
fixed layouts, mirrored by bounded readers/writers in `src/netplay_lobby.cpp`.
The team record is 13 bytes (count, three roster indices, three uint16 palette
indices and three assist choices); a proposal is 81 bytes and a match agreement
is 104 bytes. Strings have fixed zero-padded ASCII storage. Original peer packet
fields inside kind 8 retain their recovered big-endian byte order. This lobby
envelope is specific to the recomp and is separate from the retail Steam wire.
