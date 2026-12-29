# Tournament entry and local Controller Choice

Status: accepted candidate-5 Windows Release checkpoint, 29 December 2026.
This closes bounded milestones Q13/Q14 and brings the quick-win total to 14.
The published Preview 12 downloads are unchanged.

The Versus menu now routes both Local Versus and Tournament Mode through the
authored Controller Choice screen. Tournament additionally opens the original
two-player Controls editor at character select, forces the original match
rules and requires a sustained Start press to pause. Leaving a tournament
match or cancelling character select returns to Controller Choice. Cancelling
that choice exits the tournament loop and returns to the same Versus row.

## Original reachability and shared implementation

The installed `ui/config/MainMenu/versusSTEAM.ini` identifies
`ACT_LOCAL_MP` and `ACT_LOCAL_MP_TOURNAMENT`. Disassembly resolves the string
arguments omitted by the decompiler: `00655629` and `0065564D` converge at
`00656B2E` in `00655200`. The existing action-availability lookup `0045B220`
must succeed. The common branch writes manager mode 18, sets `+178` only for
the tournament action and opens `Main.gbs/Controller_Choice`.

The existing, previously compared `005844E0` component requires both sides in
mode 18. Acceptance publishes assignments and selects mode 22; cancellation
selects mode 21, including simultaneous acceptance/cancellation. The host now
uses the resulting mode rather than acceptance alone to decide whether to
start character select after the authored eleven-frame outro.

`006526A0` handles the two exits: mode 21 clears `+178` and returns to main-menu
mode 1; mode 22 preserves `+178`, sets mode 2/submode 0 and opens character
select. `00653420` saves and clears the tournament flag on main-menu return,
then dispatches `ACT_LOCAL_MP_TOURNAMENT` if it had been set. The generic
Exit Game branch in `0067F020` preserves that flag. Its achievements and
leaderboards branches explicitly clear it; those distinct exits must not be
mistaken for the ordinary match return.

| Behavior | Original evidence | Host implementation |
| --- | --- | --- |
| Tournament context | Complete predicate `0044EA30`: submode 0 and nonzero `+178` | `original_tournament` plus the local human-match context |
| Two-sided button check | `005F1800` arms `+64`; `005F6190` requires both select phases 1, opens `ButtonConfigOwnedByBothPlayers`, then clears the pending flag | Existing context `006832A0`, mode 2/submode 0/kind 17, activates both authored Controls panes |
| Match rounds | `005878F0`, override `00589170..005891A7` | Two wins for solo versus solo; one win whenever either team has multiple members |
| Match clock | `0058A190`, override `0058A4DB..0058A4F7` | 99 displayed units, 125 simulation ticks per unit, without modifying saved settings |
| Hold to pause | `005A3F00`, counters/threshold `005A4B14..005A4BEE` | Twenty consecutive Start samples; release resets the counter; resumed held Start remains inhibited until release |
| Tournament HUD | Separate global `DAT_00C5EA30`, read by HUD code | Existing `OPT_STR_TOURNEY_HUD` preference remains independent |

The forced editor reuses the already implemented capture, save, macro, label,
asset and outro paths. Both panes are active, so closing the first cannot close
the other as an untouched pane. Character-select artwork is drawn behind it;
the inactive parent navigation hint is hidden while the editor is open.

The Start gate consumes the configured keyboard bank and assigned controller,
including physical slot five. The legacy preview keyboard migration deliberately
leaves Start unmapped; a keyboard user can bind it in the initial Controls
screen. A fresh original profile supplies its original Start binding. The live
regression explicitly configures a different Start key rather than treating an
unmapped legacy Enter as a native Start input. Existing host focus/disconnect
guards remain separate from the recovered counter component.

Other tournament-flag reads include palette/unlock selection and Steam-era
achievement/statistics suppression (`004506F0`, `005FE900`, `005CF110` through
`005D0830`, and `0063AE30`). The host already exposes its installed palettes and
does not submit Steam achievement/statistics calls. These reads do not earn new
implementation credit. The flag also removes the original temporary-training
pause row in `00678FD0`; that row is not exposed by the host Versus pause menu.

## Implementation accounting

New credit is **one reachable Tournament flow, one complete native predicate
(`0044EA30`) and three recovered decision components**: tournament rule
overrides, the initial button-check predicate, and pause counters/threshold.
The two rule accessors are grouped as one component. None of the large
enclosing functions is counted as a complete recovered function.

The Local Versus entry repair inserts its missing original Controller Choice
step. Reused/verified code includes the assignment kernel/finalizer, Controls
contexts/capture/saves, local selection, match timing/round awards and results.
There are **zero new move destinations**. The unchanged inventory remains
1,630 active verified, 14 original-inactive and zero unresolved destinations;
the total number of missing runtime functions remains unknown.

## Validation scope

The complete build passes **170/170 CTests in 628.28 seconds**, with zero
failures, skips or disabled tests. Four additional frozen-binary executions
of `versus-moves-test` and `controller-moves-test` pass across `data01` and
`data02`. All **19,360 native comparisons match**: 6,292 tournament cases,
5,148 existing remap cases and 7,920 existing Controls-context cases. The
16 native-only return traces are separate from that comparison count.

The [machine receipt](checkpoints/tournament-mode.json) pins **371 source files
and 98 binaries**, the logs, original traces and renders. The manifest is
`build/remake-tournament/verified-build-5/manifest.json`, SHA-256
`2cf911092329a1760897c6d82919ae2bccacb1a72e799f7f406fb3a31efa0e6d`.
Every source and binary still matched its frozen identity after validation.
The four inspected images (`choice`, `button-check`, `remap`, `controls`)
match byte-for-byte across the two depots. Existing Controls/Remap images
also match the accepted Q11/Q12 checkpoint. This is rendered fixture review,
not an original-game screenshot-equivalence claim.

`scripts/compare-tournament.py` compares 6,292 cases with the pinned executable:
44 complete-predicate cases, 2,112 round overrides, 264 clock overrides,
1,408 button-check predicates and 2,464 pause counter/threshold cases. Sixteen
native-only routing traces are separate from those port comparisons. The
comparator names its exact boundaries and supplied services; it does not claim
complete enclosing-function or full scene-stack equivalence.

The live Versus regression checks ordinary local entry, rejected one-sided
tournament confirmation, fifth-pad P2 assignment, both Controls panes,
selection cancellation, simultaneous accept/cancel, all nine team-size rule
combinations, the configured keyboard and remapped pad hold thresholds, paused
clock, two-round solo completion, unchanged saved rules, reselection and the
exit/re-entry loop. Existing controller/Controls tests run separately.

Candidate 1 did not build because its command used the wrong menu target name.
Candidate 2 built and passed native comparisons and existing controller tests;
its tournament regression exposed the fixture's unmapped legacy keyboard Start.
Candidate 3 corrected that fixture and passed five focused tests plus four depot
executions. Render inspection then removed the underlying character-select hint.
Candidate 4's full rebuild was stopped after tracing `0067F020` showed that the
proposed generic Main Menu exit incorrectly cleared the tournament loop.
Candidate 5 corrects that integration and adds direct original return traces.
All earlier artifacts remain under `build/remake-tournament/`.

To reproduce the native tournament comparison with the installed local tools:

```powershell
python -X utf8 -B scripts/compare-tournament.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/roster-current-release/original-tournament-test.exe --module-dir output/native-compare-deps --report build/tournament-recheck.json
ctest --test-dir build/roster-current-release --output-on-failure
```

The exact full build command is retained in
`build/remake-tournament/build-all-5.cmd`; the frozen comparison, full-suite,
extra-depot and hash-check commands are in `validate-all-5.py` beside it.
Use a new evidence directory for a fresh validation; the accepted snapshot
and earlier candidates are immutable.

Full original character-select/pause presentation and timing, the original
hold-progress display, optional character-select Start-to-Controls entry,
physical devices and asset-backed Linux acceptance remain open. This bounded
mode pass does not certify every fighter/team interaction or full retail parity.
All 26 broad completion gates remain open. The previous 216-bot matrix is
separate and is not a rerun of this menu build.
