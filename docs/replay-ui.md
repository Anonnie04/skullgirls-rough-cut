# Replay Theater integration

Status: **Windows development checks passed; the full flow is not
accepted as Q19**. Replay Theater is now reachable from Extras, and recording
is enabled in the application entry points. All five initially inaccessible
menu flows now have implementations. Eighteen bounded milestones are accepted;
all 26 broad gates remain open. Preview 12 downloads are unchanged.

## What changed

One new reachable flow connects the existing recorder, saved setup, input/RNG
playback and snapshot bindings to an Extras chooser. It displays the selected
teams, colors, stage and version, handles empty/damaged files, waits safely for
an outstanding asset load before cancelling, and returns from playback to the
chooser. Recorded stage selection survives the ordinary match-loading path.

Configured keyboard/controller input drives replay controls. Both keyboard
banks can operate the chooser and playback. Select can take over either side,
including using the first player's physical controls for Player 2. Playback
does not record itself. Pausing displays replay status rather than the ordinary
match menu. Input history and replay help occupy separate screen regions.

Two recovered components are new:

| Component | Original scope | New native cases |
| --- | --- | ---: |
| Chooser navigation | `00593AD0`, stable selection after initial preview load: direction latch, repeat delay, acceleration and requested delta | 1,400 |
| Presentation skipping | Replay branch of `005A53B0`, including its `005BEEC0` predicate | 660 |

The chooser requires a neutral release for an immediate reversal; otherwise
the new direction waits for the original repeat threshold. Left/right move
one entry, up/down move 25; held navigation accelerates after 120 updates.
Sparse numbered host files wrap through valid pairs. Original discovery,
preview rendering and file services are outside the native chooser comparison.

`00458BBB` routes configured Select to action 15 / packet button 14.
`00519804` and its mode-3 jump-table branch supply quarter-speed cadence;
`005A53B0` supplies the fast-forward presentation pattern. `005BF370` loads
setup before entering the match. `00594D10` warns about a differing version
without rejecting it. These callers guide the integration; tracing them does
not count as implementing their entire bodies.

One **existing recorder repair** is separate from the new UI: CPU matches
ignore physical buttons held on the CPU side during intro selection. The
recording now stores that applied choice. Replay slots become human-controlled
types in `005BF370`, so retaining ignored physical input previously selected a
different intro and diverged at frame zero. No AI implementation is added.

The existing codec, sidecar handling, storage, playback decisions, snapshot
consumers, input mappings, asset loaders and roster simulation are reused and
verified. There are **zero new complete native bodies or move destinations**.
MSVC `/bigobj` is a separate build repair for the shared fighter tests and CPU
roster target; it changes no gameplay behavior.

## Verification

All **11,717 native component comparisons match**: **2,060 new cases** above
and **9,657 existing replay cases reverified**. The original executable remains
pinned to `c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
`scripts/compare-replay-ui.py` documents the entry/stop boundaries and supplied
context; the other replay runners retain their earlier scopes.

Both installed depots pass the menu test, including an actual-stage
**12,635-frame** record/save/load/playback round, asynchronous cancellation,
configured controls, pause/resume, fast-forward, rewind, selected-side takeover,
restart/clear, version warning, damaged-file recovery and return to Extras.
Eight inspected UI states have identical pixels across the two depots. The
pause fixture freezes the authored white intro flash; these images do not
establish full original presentation or audio equivalence.

The final Windows Release build passes **178/178 CTests in 367.12 seconds**.
Both depots also pass 54 human-input and 54 CPU-origin complete
record/save/load/playback/rewind rounds each: **216 roster rounds and
1,513,964 recorded frames**. Every lead fighter appears in solo, duo and trio
teams with rotating reserves; these are equal-size matchups, not every possible
team combination. Each human matrix contains 376,276 frames; each CPU matrix
contains 380,706. No direct script state writes were observed in the CPU runs;
this does not certify boss/tutorial scripts or every AI decision path.

Each replay frame matches the existing logical netplay checksum after excluding
only physical held/queued inputs outside the simulation. The comparison retains
applied previous input, commands, RNGs, teams, effects and the existing hashed
simulation fields. This is host round-trip evidence, not full-memory or native
retail-match equivalence. The two actual-stage UI rounds above are additional
checks, separate from the 216-round roster count.

The [machine receipt](checkpoints/replay-ui-development.json) pins **399 source
files, 96 participating test/application binaries and 63 evidence files**.
The first CPU candidate's frame-zero failure, COFF build failures and interrupted
development runs are retained separately. Full build 3 is accepted; the complete
suite was restarted after adding `/bigobj` to the separate CPU roster target.
All four earlier replay checkpoints retain their original source, binary and
evidence hashes. No older receipt is promoted into current-build acceptance.

## Reproduction

Build in the Visual Studio x64 developer environment:

```powershell
cmake --build build/roster-current-release --parallel 4
ctest --test-dir build/roster-current-release --parallel 2 --output-on-failure
build/roster-current-release/replay_ui-moves-test.exe F:/Steam/steamapps/common/Skullgirls/data02
build/roster-current-release/replay-moves-test.exe F:/Steam/steamapps/common/Skullgirls/data02 --cpu
build/roster-current-release/replay-moves-test.exe F:/Steam/steamapps/common/Skullgirls/data02 --roster
python -X utf8 -B scripts/compare-replay-ui.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/roster-current-release/original-replay-test.exe --module-dir output/native-compare-deps --report build/replay-ui-native.json
```

Run the three asset-backed commands again against `data01`. Use separate
working directories to preserve their generated files and screenshots.

## Remaining shared blockers

- **Online recording:** `005BFE90` / `005C0040` distinguish ordinary and online
  save lifecycles. The later recorder now replaces predicted frames during
  rollback and publishes confirmed settled rounds. The two-round fixture passes
  on both depots, including save-failure retry, spectator catch-up and abandoned
  rounds; see the [Dahlia build receipt](dahlia-user-report-2026-12-29.md), which
  includes these pending changes. Wider online roster/team coverage and real
  network acceptance remain open; this does not close Q19.
- **Compatibility:** current host metadata uses the shared `rough-cut-replay-1`
  version string. Per-build/asset compatibility identification and complete
  imported-native round behavior remain unverified. A version warning alone
  does not establish deterministic cross-build playback.
- **Presentation and platforms:** finish original transitions, localization,
  team-preview layout and audio/fast-forward timing; exercise real controllers
  and asset-backed Linux playback. Windows renders and asset-free Linux package
  checks cannot substitute for these tests.

These requirements retain the acceptance scope established in the
[foundation ledger](replay-foundation.md). The new reachable flow is counted
as implemented development work, not as a completed mode or another accepted
checkbox. The earlier 216-bot matrix and frozen-combat comparison are separate.
