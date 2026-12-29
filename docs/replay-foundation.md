# Replay files and control foundation

Status: **Q18 is accepted as a bounded component milestone**. The later
[Replay Theater integration](replay-ui.md) makes the flow reachable; its
full acceptance remains open. At the Q18 checkpoint the menu was still
unavailable. This checkpoint does not certify
recording, playback, replay menus or a completed mode. All 26 broad gates
remain open; Preview 12 and the prior bot matrix are unchanged.

## New implementations and existing verification

Four recovered components are new:

1. `0046CAA0` / `0046CEC0` ordinary five-byte input codec. Direction and the
   first twelve button states round-trip through the original mappings. The
   writer encodes a thirteenth state, but the original reader consumes it and
   forces the final three button slots to released. Invalid directions retain
   the prior value; new round records initialize it to 9 (`0057B1F0`).
2. `005BEFA0` / `005C01C0` ordinary binary round reader/writer: endian marker,
   format version 2, frame count, two input packets and two RNG words per frame.
   Opposite-endian words are supported. Trailing original GGPO logs are retained.
3. Replay sidecar writer and replay-specific metadata handling: version,
   ordered teams, colors, assist-header ordinals, voice directives and signed
   RNG words. `005AB1F0` proves that `TransitionNum` is an assist-list index,
   rather than a move number. Its asset-bound resolution remains integration work.
4. `005A39F0` control decisions: display toggles, 125-tick checkpoint requests,
   slow-motion/speed controls, checkpoint restore requests and takeover-side/hold
   decisions. Actions are returned for a consumer; deciding to restore a
   checkpoint does not itself restore gameplay state.

New host infrastructure stores numbered `.ini` / `.rnd` pairs in a caller-owned
folder. It reserves a free number, stages both complete files, publishes the
setup first and binary last, and never deliberately replaces an existing file.
Missing pairs are omitted from discovery; gaps and reserved numbers are handled.
Readers reject malformed/truncated or oversized inputs. Save failure leaves the
caller-owned recording available to retry. This is not a two-file atomicity claim.

The existing `FightDefinition` reader is reused and verified for the basic
team/stage/round fields exercised by native sidecars. It is not recounted as
a new implementation. There are **zero new complete native bodies, gameplay
destinations, reachable menu flows or repairs to existing gameplay** in Q18.

Host malformed-file bounds and sparse-pair discovery are explicit differences
from the original's permissive reads and contiguous-number search (`005BF9D0`).
Encounter-only modifiers cannot be silently discarded by the sidecar writer.
Host filesystem behavior is checked separately from native-format comparisons.

## Evidence and reproduction

The frozen Windows Release component target passes **one focused CTest** and
**9,273 native comparisons with zero mismatches**:

| Group | Cases | Executed original scope |
| --- | ---: | --- |
| Packet encode/decode and binary round format | 6,992 | Codec entry-to-return; loader `005BF0EA..005BF294`; writer `005C0469..005C087D` |
| Setup sidecars | 486 | `005C0A7E..005C10B5`, all 18 fighters and all nine team-size pairings |
| Replay control decisions | 1,795 | `005A39F0` entry-to-return, with checkpoint and HUD services supplied |

The original executable is pinned to SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
Comparison runners describe supplied services and stop boundaries explicitly.
The sidecar check executes the original writer, then compares the host's parsed
and reserialized metadata. It does not execute the entire original INI reader.
Online-name escaping and filesystem services are outside that native comparison.

Unit checks cover opposite-endian files, every truncation of a one-frame record,
version/count bounds, optional trailers, numeric setup errors, paired storage,
non-overwrite, sparse discovery, failed-save retry and sequential checkpoint /
takeover controls. No installed game assets are required by the host unit test.

```powershell
cmake --build build/roster-current-release --parallel 3 --target original-replay-test
ctest --test-dir build/roster-current-release -R '^original-replay$' --output-on-failure
python -X utf8 -B scripts/compare-replay.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/roster-current-release/original-replay-test.exe --module-dir output/native-compare-deps --report build/replay-codec-check.json
python -X utf8 -B scripts/compare-replay-setup.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/roster-current-release/original-replay-test.exe --module-dir output/native-compare-deps --report build/replay-setup-check.json
python -X utf8 -B scripts/compare-replay-controls.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/roster-current-release/original-replay-test.exe --module-dir output/native-compare-deps --report build/replay-controls-check.json
```

The [machine receipt](checkpoints/replay-foundation.json) pins 388 source files,
one executable and retained evidence. Their hashes remained unchanged through
validation. This component-only change did not rebuild the application or rerun
the full suite; Q17's 175-test receipt remains separate. Intermediate native-only
probes and a disassembly begun at an invalid instruction boundary are retained
as research artifacts and excluded from the accepted comparison count.

## Remaining connected work

- Record applied input and both RNG states at the original lifecycle boundary,
  including intros and settled rounds; handle rollback without duplicate frames.
- Resolve `005BF370` setup against installed characters, playable/duplicate-team
  validation, palettes, assist ordinals and voices. Invalid assist ordinals set
  both the stored ordinal and move to zero in `005AB1F0`; this must not be
  confused with resolving the first assist's move.
- Connect `005BF6C0` input playback, checkpoint capture/restore (`005BEBF0` /
  `005BEE20`), takeover and the `005A3D40` action consumer to existing snapshots.
- Reach the original Replay Theater selection from Extras, including empty/error
  states, version warning, cancellation and gameplay return. `006561C7` schedules
  state 7; `00593AD0` / `00594D10` update and draw that chooser.
- Test complete record/save/load/playback rounds, all fighters/teams, presentation,
  Linux and the affected full suite before accepting the user-facing flow.

Follow-on caller tracing at `00519804` identifies the `+420` value toggled by MK
as quarter-speed slow motion (mode 3), rather than pause. The compared 0/3 state
updates are unchanged; the development field name and description are corrected.

The subsequent [runtime component receipt](checkpoints/replay-runtime-components.json)
records one additional new component: `005BF6C0` input selection, RNG restore,
neutral exhaustion and takeover cursor timing. Its 384 native comparisons pass.
New host checkpoint storage follows `005BEBF0`, `005BEE20` and `005A3D40`; unit
sequences check rewind, replacement, takeover restart/clear and capture failure.
The four Q18 groups are reverified separately: **9,273 existing component cases**,
for **9,657 total native comparisons**, all matching. The expanded focused CTest
also passes. These components are not yet bound to the application's snapshot,
recording or menu lifecycle and do not close another checkbox.

The next [recording development checkpoint](checkpoints/replay-recording-development.json)
connects live offline-versus recording to the actual input and round lifecycle.
It captures applied inputs after delay/AI, includes intro/result frames, excludes
pauses and abandoned rounds, and retains completed recordings across save failure.
A bounded, versioned host trailer preserves exact held/queued-edge tuples and
host initial state that the original packet alone cannot represent. This extension
is host infrastructure; the original packet format remains independently verified.
The expanded unit checks and a Filia/Robo-Fortune timed-round fixture pass on
both depots: **12,635 frames and 303,333 trailer bytes per run**, including a
failed-save/retry check. Recording is not yet enabled in the application entry
points. Playback, checkpoint binding, menu integration, online recording,
all-roster/team round trips and the full affected suite still remain. This is
development progress, with no additional completed milestone or native-body credit.

The next simulation pass binds saved setup, applied input and both RNG capture
points to the live host. Existing simulation snapshots now serve replay rewind
and takeover, including its original lead-in, selected-side substitution and
restart/clear actions. Teams, palette numbers, stage, clock, rounds, voices and
assist ordinals are installed before starting the round. One shared fallback
correction retains invalid assist indices through metadata serialization and
prevents Filia from replacing the original zero move with a default Updo.

New host bindings and that fallback repair are separate from verification of
the existing simulation, snapshot and replay components. All **9,657 existing
native comparisons** still match; no new native component, complete body,
destination or reachable menu flow is counted. The focused component test and
Windows application rebuild pass. Menu access, configured playback controls,
CPU-origin playback, rollback-safe online recording, imported-native behavior,
full-suite and Linux acceptance remain open. CPU scripts can write fighter or
effect state beyond inputs; human-input replay checks do not cover those writes.

The [simulation receipt](checkpoints/replay-simulation-development.json) freezes
**395 source files and three binaries**. Both installed depots pass **54 complete
record/save/load/playback/rewind rounds each**, covering all eighteen lead
fighters in solo, duo and trio teams: **752,552 recorded frames in 108 rounds**.
Every frame matches the existing logical netplay checksum after normalizing
only physical held/queued inputs outside the simulation. The same fixture
also verifies takeover lead-in, selected-side input, restart/clear and rejection
of invalid teams, palettes, stages and empty rounds. This is host round-trip
evidence, separate from the native component comparisons and from retail match,
pixel/audio, CPU-origin or exhaustive team-combination parity. The completed
milestone count remains eighteen; all 26 broad gates remain open.
