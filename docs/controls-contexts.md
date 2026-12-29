# Controls from a paused match

Status: bounded Windows flow passed; Q10 complete. This development pass extends the existing
Controls editor to offline pause menus. It does not close M07 or certify all
Controls contexts, devices, platforms or original presentation.

## Original entry and shared decisions

The original `helpInGame.ini` routes Controls through `ACT_BUTTONCONFIG`.
`0066FBB0` writes `StartButtonConfig` through `0067D120`. The paused-player
handler `005A3F00` consumes that status and requests either `ButtonConfig` or
`ButtonConfigOwnedByP2`, based on its player index. The factory `005D5440`
selects kind 15 or 16; the latter write is at `005D6979`. Both enter
`0066CC40` and the shared initializer `006832A0`.

The new decision component follows `006832A0` for configuration, asset, view,
pane count, first player and activation flags. Main-menu Controls uses
`Options.gbs`; gameplay uses `InGame.gbs`. Local Versus and Training expose
both panes; the other covered offline contexts expose the menu owner's pane.
Player-two entry activates the second pane when both are present. Closing
that pane also closes the untouched first pane through the existing
`0067D380` composition. The single-player host categories use a representative
value for the initializer's common single-owner branch; this does not claim
recovery of every numeric game-type enum.

`0066D980` iterates logical players and local pane indices separately.
`0066CFD0` supplies the logical player label, while `00675FE0` addresses row
slots by local pane index. Thus an owner-only player-two screen uses the first
visual pane with player-two bindings and label. The authored gameplay intro
and outro clips contain seven frames; main-menu clips contain six.

## Native comparison

`scripts/compare-controls-context.py` executes the supplied original
initializer from entry through return. **7,920 cases match with zero
mismatches**, covering eight modes, eleven submodes, five owner values, six
kind values and three starting vector capacities. The comparison includes
configuration/asset/view strings, normalized kind, owner, declared and actual
pane counts, activation flags and reset fields.

Allocation, owner lookup, string assignment, free and empty-pane/vector-copy
services are bounded fixtures. They are explicitly intercepted and recorded;
this comparison does not certify those native services or the full initializer
body as newly implemented. Original executable SHA-256:
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

```powershell
python -X utf8 -B scripts/compare-controls-context.py `
  --exe <original-SkullGirls.exe> `
  --test build/roster-current-release/original-controls-context-test.exe `
  --module-dir output/native-compare-deps --report <fresh-report.json>
```

## Accounting and remaining scope

New work is **one recovered decision component and one shared reachable
pause-to-Controls flow**. No complete native function body or move destination
is added in this pass. Existing binding capture, persistence, remapping,
gameplay and mode progression are verified separately. Render/context adapters
and pause dispatch are part of connecting this new flow, not extra native
implementations.

## Accepted build and checks

The final candidate-3 application and affected tests rebuilt successfully.
All **13/13 focused CTests passed in 69.71 seconds**, with zero failures or
skips. These cover runtime-data, original Controls/context/remap components,
Controls profiles, controller input, settings, intro/loading, online input,
Versus, Arcade/Survival, lessons and Story. **Eight additional executions** of
the frozen controller, settings, Story and Arcade tests passed across `data01`
and `data02`. The [receipt](checkpoints/controls-contexts.json) pins **362 source
files and 14 binaries**, original identities, commands, logs and images.

The new live regression enters from Training, local Versus and the CPU-match
context with player-two ownership. It checks keyboard and simulated second-pad
Start, immediate keyboard-bank selection, native activation flags, isolated
capture, save/reload, combat consumption, paused state, seven-frame exit and
automatic closure of an untouched other pane. Separate tests open and cancel
Controls inside actual Story and Survival encounters without changing health
or advancing/retrying the encounter. Physical controller hardware is not part
of these simulations.

All three final in-game fixture renders were inspected. The main-menu Controls
render changes only the player header labels, now localized through the
`0066CFD0` behavior; the observed changed bounds are x=264..1008, y=92..112.
Controller Remap renders remain byte-identical to the previous accepted build.
These are render/regression checks, not original-game screenshot equivalence.

Candidate 1 passed its build and initial smoke. Candidate 2 passed the same
thirteen focused tests and eight depot executions, but subsequent original
entry tracing exposed missing kind-16 activation on player-two entry. Candidate
3 fixes that integration and adds regressions for it; the earlier passing
results and binaries remain preserved rather than being relabeled as complete.

The configured suite now contains 167 tests. This pass did not rerun the full
suite or the 216-bot matrix. Their earlier accepted pins remain separate.

## Remaining acceptance

At this checkpoint the in-game Help shell retained host instructions and
opened the full settings page. The later [Q11/Q12 pass](ingame-help-settings.md)
implements the original How to Play artwork and `optionsInGame.ini` subset,
with its own immutable build and acceptance results. Q10 itself excludes character-select
and online Controls entry, tutorial-specific pause layout, hardware glyph
detection, physical-device checks, Linux gameplay and complete original pause
presentation. The full remake's 26 broad gates remain open.

Earlier 165-test and 216-bot checkpoints remain separate evidence. They must
not be represented as reruns of this development binary.
