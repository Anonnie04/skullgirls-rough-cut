# Temporary multiplayer development host

The temporary host provides live input transport for the existing GGPO core.
It also carries the [recovered original packet functions](original-netplay-protocol.md)
through relay version 2, including their handshake, compression and retransmission.
It pairs two Rough Cut development clients, assigns sides, agrees on each side's
frame delay, and supplies a shared RNG seed. It is a separate protocol, with no
retail Skullgirls or Steam interoperability. The game now uses relay version 3
for its [Steam-free multiplayer menus, lobbies and spectators](multiplayer.md).
Versions 1 and 2 below remain available for lower-level development tests.

Start with Python 3.10 or newer, from the repository:

```powershell
python scripts/netplay_host.py
```

The default address is `127.0.0.1:24517`. Stop with Ctrl+C. For Internet play
use the [TLS host instructions](multiplayer.md#hosting-over-the-internet).
The same TLS listener supports all three protocols. To use an unencrypted
trusted LAN, explicitly pass `--bind 0.0.0.0 --allow-insecure-lan` and select
`NetSecurity::lan` in the transport. Never forward this mode publicly.
Generate a fresh shared token for each pair:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(24))"
```

Rooms accept exactly two clients with the same token (16–32 ASCII letters,
digits, underscores or hyphens) and identical compatibility label (1–16 bytes).
Choose a label identifying the same code, assets, match configuration and input
mapping; the host compares labels but does not verify those properties itself.
There are at most 32 rooms by default. Handshakes time out after 5 seconds;
waiting for a partner or receiving the next input times out after 30 seconds.
`--timeout` and `--max-rooms` adjust those development limits. A malformed input,
disconnect or timeout closes both sides and frees the room; reconnect starts a
new match, without restoring the previous match.

Link a version 2 development client against `skullgirls_netplay_tcp`.

```cpp
auto transport = std::make_shared<skullgirls::TcpNetplayTransport>(
    "127.0.0.1", 24517, room_token, compatibility_label, 2);
const auto agreement = transport->agreement();
// Initialize identical teams, stage and rules, using agreement.seed.
skullgirls::OriginalNetplayProtocol::Config config;
config.magic = local_nonzero_magic;
config.local_delay = agreement.local_delay;
config.remote_delay = agreement.remote_delay;
auto protocol = std::make_shared<skullgirls::OriginalNetplayProtocol>(
    transport, config, clock_ms, random_word, forward_session_event);
skullgirls::NetplaySession session(agreement.side, callbacks, protocol,
    agreement.local_delay, agreement.remote_delay);
protocol->start();
```

Supply the [protocol callbacks](original-netplay-protocol.md) and forward each
event to `session.notify` after constructing the session. Pass a nonzero lobby
role after `NetSecurity` to request version 3.

Connection and agreement have a bounded blocking wait (30 seconds by default),
so construct the transport away from the UI thread. All subsequent calls belong
to the simulation thread; the adapter is not thread-safe. Catch transport errors
around `idle()`/`step()`, notify `Event::disconnected` and tear down the match.
Do not continue after a transport error. The packet adapter buffers partial
TCP records and caps queued writes at 256 KiB. Input delay is fixed for each
session. The test peer in `tests/netplay_tcp_peer.cpp` retains the separate
version 1 frame adapter with a 64 KiB send limit and sequential frame checks.

Protocol v1 is little endian. Each client sends a 64-byte hello: `SGTH`, one-byte
version 1, one-byte delay (0–35), two zero bytes, a zero-padded 32-byte room token,
a zero-padded 16-byte compatibility label and eight zero bytes. Once paired,
each receives a 16-byte welcome: `SGOK`, one-byte side (0/1), local delay, remote
delay, zero byte, uint32 seed and uint32 version 1. Input records are uint32
frame plus the existing 21-byte `NetInput` encoding. The first frame is the
sender's agreed delay; subsequent frames must be consecutive. Boolean byte 20
must be 0 or 1. The host forwards records only to the other player in that room.
No saved state, resource pointer or asset is transmitted.

Build and validate on Windows:

```powershell
cmake -S . -B build-netplay-host
cmake --build build-netplay-host --config Release --target netplay-test netplay-protocol-test netplay-tcp-peer netplay-moves-test -- /m:1 /nr:false
ctest --test-dir build-netplay-host -C Release -R "^(netplay|netplay-protocol|netplay-host|netplay-moves)$" --output-on-failure
```

Relay version 2 uses the same hello/welcome layout with version 2 and carries
uint32 length-prefixed opaque packets (7–4,135 bytes). Use
`TcpNetplayTransport(..., timeout_ms)` beneath `OriginalNetplayProtocol`.
The room handshake agrees on the development match; the original five-round
peer handshake then runs between the clients before GGPO receives running events.

The host test checks fragmented/coalesced records, incompatible and full rooms,
invalid tokens/delays, nonconsecutive inputs, partner timeout, room cleanup and
reuse. It also starts two separate C++ clients against a real TCP listener,
checks asymmetric frame delays, requires actual rollback, and compares both
180-frame deterministic fixture simulations with confirmed-input execution.
The version 1/2 fixture's input meanings are test-only. The version 3 game flow
has explicit recomp input mapping, match setup/UI, logical desync checks,
spectators and time-sync pacing. The mixed Windows and Linux checks cover
specific fixtures. The Steam binding remains intentionally excluded.
