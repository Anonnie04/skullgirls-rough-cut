# Local check 10 · Late tag contact and menu input

## Why the late crash passed the earlier suite

[Candidate 09](polish-09.md) completed the 600-tick roster smoke test.
The failing fight reached the simultaneous contact on tick 11,501.
The last flushed telemetry row in the failed run was part of tick
11,493. Capturing the contact during the simulation located the event
eight ticks later. Both old and new runs used private test state.

Filia's tag-controlled heavy punch and Black Dahlia's airborne light
punch connected in the same collision pass. Starting Dahlia's hurt
animation cleared her outgoing hit before it was read. The tag-in now
queues the impact until both contacts resolve, preserving the preceding
air reaction flag. A separate experiment that only saved the hit
descriptor finished the fight but changed the recoil trace at tick
11,513. The chosen change keeps the original pose available while both
attacks resolve. Recoil still needs independent reference comparison.

| Simulation tick | Filia | Black Dahlia | Hit stop |
| ---: | --- | --- | --- |
| 11,500 | j.Fierce · 6,730 HP | j.LP · 4,148 HP | 0 each |
| 11,501 | Hit reaction · 6,405 HP | Hit reaction · 2,798 HP | 11 each |

The reduced fixture in [cpu_roster_test.cpp](../tests/cpu_roster_test.cpp)
also checks both player orders and both facings. With full starting
health the four cases require 15,175 and 14,150 HP at the contact,
one hit each and two active reactions. The full case is now a registered
test named `cpu-roster-filia-contact`. Reproduce with

```powershell
ctest --test-dir build/roster-current-release -R '^cpu-roster-filia-contact$' --output-on-failure
```

A worker that exits before its summary now leaves the exit code,
completed row count and log hash in the [matrix runner](../scripts/run_cpu_roster.py)
manifest. The runner fails the sweep if any worker is incomplete.

## Gallery, Credits and Contributors

Each scenario below failed with both layouts before the repair. The
isolated builds used the same keyboard and simulated controller events.
The cancel checks were run independently so that earlier failures could
not hide them.

| Action in one tick | Previous behavior | Expected and verified |
| --- | --- | --- |
| Keyboard and P2 Start in Credits | Toggled twice | Pause once and stay paused while held |
| Keyboard Escape and P2 cancel while paused | Resumed, exited and restored menu music | Resume once and keep the credits track |
| Open BGM while P2 confirms | Started the first track | Display choices and wait for a fresh press |
| Open BGM while P2 cancels | Closed the new dialog | Keep the dialog open until another press |

The Credits handler consumes one pause or cancel edge per update. The
Gallery still polls both players when the music dialog opens, so a held
button cannot trigger it a tick later. The Gallery fixture exercises all
49 music choices and a deliberate later restart. These tests check
audio requests. The separate Windows audio test exercises muted playback.

The screen comparison (local file `build/polish-10/review/index.html`) covers 17
Gallery, Credits, Contributors, Help and settings frames. Both isolated
layouts and the integrated data01 run produced the same PNG files.
The new test took its BGM capture one tick later and the movie return
25 ticks later. The animated arrow and selection frame changed. With
the prior test timing, all seven Gallery images matched check 09 exactly.
See `build/polish-10/input-audit/capture-09/summary.json`.

A second comparison included all 30 frames from the additional data01
tests. The only other difference was the recorded build identifier in
Replay Theater. The entire pixel change was confined to its text line
at y = 374–392. All four lesson screens matched. The hashes are in
`build/polish-10/review/all-extra.json`.

## Lesson and Challenge checks

This build includes the [lesson key and AI callback changes](polish-09.md).
[Keyboard coverage](lesson-coverage.md) includes saved results for
Combo Stages and Infinite Prevention. Full Undizzy behavior, the remaining
air chain and the other uncompleted paths still need verification.
The Challenge timing experiment isolated callback order. Direct entry
and sequential entry can still have different intro durations at the
same seed.

## Integrated results

The [Windows receipt](checkpoints/polish-10.json) identifies the pinned
sources, build, comparison logs and previous executable. All 184 tests
passed without skips. Ten extra data01 tests passed. Both private
1280×720 windows responded to three messages each and exited cleanly.
The desktop shortcut targets the verified application. All 34 local
archive pairs and the supplied Steam executable retained their hashes.

| Coverage on each data layout | Observed result |
| --- | --- |
| CPU fights across 18 fighters, six difficulty levels and both orientations | 184 knockouts and 32 timeouts |
| Simulation ticks across the 216 fights | 1,655,478 |
| Restore and replay starting at tick 240 | 90 matching input and state checks per fight |
| Story and Challenge starts | 129 Story and 26 Challenge cases, zero starting state differences |
| Lessons | 116 starts, 23 saved tutorials and seven saved trials, 222 named steps |
| Muted audio | 34 character voice banks, 252 selection checks and 77 match and pause cues |

The runner used three workers for data01 and four for data02. All
216 frame traces matched byte for byte between the two layouts. All
215 completed traces from 09 stayed unchanged. The repaired case
finished in 12,662 ticks by timeout. Local raw results and the hashes
are in `build/polish-10/cpu/comparison.json`.

The smoke and extended runs use isolated profiles. They establish
repeatability on this Windows host. The CPU fight outcomes still need
comparison against the original. The start comparisons do not establish
Story wins, full Challenge clears or all trial objectives. Live audio
quality, physical devices, native Linux and real network conditions
still need separate checks.
