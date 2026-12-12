# Recovered original multiplayer packet functions

`src/netplay_protocol.cpp` ports the two-player packet path from the local
`output/SkullGirls.cpp`. This adds the missing protocol between the existing
GGPO synchronization core and a message transport. Decompiled addresses are
evidence for each port; the decompiler's object offsets and raw pointers are
replaced by bounded containers and explicit byte access.

| Original function | Ported behavior |
| --- | --- |
| `006a3600`, `006a3870`, `006a50b0` | Packet length, checksum verification/generation, network-byte-order magic and sequence fields |
| `006a4880` | Remote magic and 16-bit sequence filtering |
| `006a4c00`, `006a4a90`, `006a56c0` | Request/reply synchronization, five successful round trips and connection events |
| `006a5210`, `006a4080` | Compressed input generation/decoding and piggyback acknowledgements |
| `006a6100`, `006a6130`, `006a6170`, `006a6330`, `006a6360` | Least-significant-bit-first bitstream with nine-bit input bit indices |
| `006a43e0`, `006a5030` | Explicit acknowledgements; retire frames strictly older than the acknowledgement |
| `006a4fb0`, `006a4500` | Pending input transmission, 200 ms retransmission, keepalives, connection interruption/resume and timeout |
| `006a49e0`, `006a4a20` | Quality report/reply, signed remote frame advantage and round-trip measurement |
| `006a3ce0` | Disconnect request (local teardown is immediate in the port) |
| `006a5fe0`, `006a6020` | Forty-frame advantage history, rounded half-difference, one-frame minimum and 75-frame cap |

The packet header is seven bytes: big-endian uint16 checksum, uint16 magic,
uint16 sequence, then uint8 type. Types 1, 2, 5 and 7 are 11 bytes; type 4 is
12 bytes and keepalive type 6 is seven bytes. Input type 3 has a 39-byte prefix:
four five-byte connection statuses at offset 7; big-endian start frame at 27;
disconnect byte at 31; big-endian acknowledgement at 32; big-endian bit count
at 36; input size at 38; compressed bits at 39. The original 21-byte input
record remains unchanged.

Each frame encodes zero or more changes as a one bit, the new bit value, and
a nine-bit index, followed by a zero frame terminator. Bits are packed from
the least significant bit. Retransmissions start from the last retired input
baseline. The decoder skips changes for already delivered frames and commits
only complete valid packets. Packet-length, index, queue and acknowledgement
validation are stricter than the decompiled unchecked memory accesses.

The checksum follows the original 20-byte folding loop, including its final
16-bit arithmetic. The sync request with magic `1234`, sequence `0000` and
request `00005678` is `6e16123400000100005678`. This is a source-derived test
vector; no retail network capture or interoperability is claimed.

The port retains a maximum of 599 pending frames. Compression stops at a whole
frame within the 4,096-byte payload allocation and sends remaining frames after
acknowledgements. The original receive call uses a 4,096-byte total buffer,
so retail behavior for near-capacity packets still needs capture verification.
Handshake retry intervals are 500 ms initially and 2,000 ms thereafter, with
a 30-second handshake timeout. The caller configures interruption and disconnect
timeouts; defaults are 750 and 5,000 ms. Time differences use uint32 milliseconds.

For development, `TcpNetplayTransport(..., timeout_ms, true)` negotiates relay
version 2. The relay carries a little-endian uint32 packet length followed by
the recovered packet bytes, without decoding them. Version 1 clients retain
their existing frame transport. Different versions cannot enter the same room.

Construct `OriginalNetplayProtocol` with the packet transport, nonzero local
magic, agreed delays, a monotonic millisecond clock, random-request generator
and an event handler forwarding events to `NetplaySession::notify`. Construct
the session with this protocol as its frame transport, then call `start()`.
`step()`/`idle()` pump the protocol through `receive_input()`; call `poll()`
while waiting for a connection. Events must not destroy/reenter the protocol.
Transport exceptions are fatal for that match and must be handled by the caller.
All protocol/session operations run on the same simulation thread.

Tests cover fixed byte vectors, handshake events, acknowledgements, malformed
records, sequence rollover, packet loss/reorder/duplicates, timeouts and time-sync
limits. The host suite also runs two separate C++ processes through relay v2.
The combat regression exercises the same packet path against the recomp's
save/load/advance callbacks and confirmed-input baseline.

The [Steam-free multiplayer flow](multiplayer.md) now supplies lobby/match
agreement, ready/load barriers, active connection statuses, spectators, packet/
byte/bandwidth statistics and frame pacing, and exposes these in the game menus.
The reliable lobby relay replaces Steam identity/transport and its disconnect
teardown; the original five-second unreliable-transport linger is not used there.
The recomp has explicit versioned gameplay input semantics and confirmed-state
checksums. Retail field interpretation/interoperability remains research, rather
than a prerequisite for playing between compatible recomp clients. Steam itself
remains intentionally excluded.
