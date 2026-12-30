# Remake completion task

**Preview 14** includes the changes through local check 20. Follow the
[local verification pass](../COMPLETION_CHECKLIST.md#current-verification-pass).
The goal is observable original behavior on Windows and Linux within
`COMPLETION_CHECKLIST.md`; its Steam-service exclusions still apply.

[Local check 20](polish-20.md) passed 185/185 Windows tests and is staged for
desktop testing. [Its receipt](checkpoints/polish-20.json) is separate from
release and historical milestone evidence.

### Preview 14 downloads

The [release](https://github.com/Anonnie04/skullgirls-rough-cut/releases/tag/v0.1.0-preview.14) includes the Windows installer, Linux
AppImage, completion checklist and checksums. The [publication receipt](checkpoints/preview14.json)
records their hashes, both [package builds](https://github.com/Anonnie04/skullgirls-rough-cut/actions/runs/52762613576) and the separate
Preview 13 upgrade checks using the candidate and public Windows downloads.
The desktop shortcut still uses the local build.

### Earlier milestones

The last numbered milestone was **Q18 Replay foundation**, with four new recovered
components, paired-file storage, one passing focused CTest and 9,273 matching
native comparisons. The [ledger](replay-foundation.md) separates existing
encounter-reader verification and all remaining runtime integration. There are
now eighteen bounded milestones; Replay Theater and all 26 broad gates remain
open. The full Q17 application suite and earlier bot matrix remain separate.

Subsequent [replay development](replay-foundation.md) connects live recording,
setup/input/RNG playback and rewind/takeover to the existing simulation.
The subsequent [UI integration](replay-ui.md) enables application recording,
the Extras chooser, configured playback controls and return. It adds one
reachable flow and two recovered components, with a separate CPU-intro
recording repair. All five initially inaccessible menu flows now have
implementations. Full replay acceptance remains open, so the accepted
milestone count stays eighteen; new work and existing verification remain
separate in that ledger.
The [frozen UI development receipt](checkpoints/replay-ui-development.json)
records 178/178 Windows CTests, 216 human/CPU roster replay round trips across
both depots and 11,717 native component comparisons with zero mismatches.
It pins 399 sources, 96 participating binaries and 63 evidence files; the
earlier bot-gameplay and native combat receipts remain separate.

## Preview 13 publication and break

The [release receipt](checkpoints/preview13.json) records the full 181-test local
Windows suite, both platform package checks, public download hashes and the
Preview 12 upgrade checks. The [Dahlia report](dahlia-user-report-2026-12-29.md)
retains its separate 56 native host cases and 24 bot matches. New online recorder
and name-escaping components are separate from existing code verified; no new
move destinations or complete native bodies are counted in this latest pass.
The result-screen bomb cleanup is an explicit local presentation rule.

The [break checkpoint](checkpoints/preview13-break.md) preserves the next shared
blockers. Eighteen bounded milestones are accepted and all 26 broad gates remain
open. The remake is not complete.

## Starting point

- The accepted bot-gameplay build passed 216 matches, 60 selected CTests,
  12 original capture comparisons and 20 original release/timer controls.
  Its checkpoint and immutable binaries remain separate.
- The residual move ledger has 1,630 active verified destinations, 14 original
  inactive destinations and zero unresolved destinations. Do not reopen the
  inactive entries or count unmeasured input links as missing move bodies.
- The checklist has 26 named engine, mode, network and platform requirements.
  Most have implemented subsets and unverified acceptance scopes. There is no
  established finite count of remaining missing runtime functions.
- At task start, five main-menu flows were confirmed inaccessible:
  Controls, Controller Remap, Official Art Gallery, Replay Theater and
  Tournament Mode. These are five user-facing flows, not five functions.

## Work and acceptance order

1. Revalidate the current shared runtime against the frozen 20,166 combat
   cases and 1,208 shared regressions. Preserve equal original misses and
   unsupported positive-control annotations. Group first divergences by shared
   input, reaction, capture, ownership and team controllers; use the original
   functions to resolve each blocker before changing behavior.
2. Join ordered input-route, live defense, complete team and mixed-character
   coverage. Resolve actual implementation gaps; keep unmeasured routes and
   original-inactive routes distinct from defects.
3. Complete supported modes and objectives through wins, losses, retries,
   resets, progression and persistence, including original boss behavior.
4. Complete the five missing menu flows and remaining settings/save consumers.
   Start Controls from its already recovered native capture, binding, update,
   glyph and macro functions; finish input adapters, authored screen flow and
   persistence as one connected implementation.
5. Verify presentation, resources, attachments, stage animation and audio
   timing with the supplied original assets and executable.
6. Complete network, platform and packaging gates. Record Windows/Linux,
   hardware, real-network and installation evidence separately. A local test
   must not stand in for a platform or hardware check that has not run.

For every closed item retain the original function addresses, source/data and
binary identities, reproduction, test results, and separate counts for new
implementations, repaired existing paths, and existing code verified.
The task is complete only when all required acceptance items are resolved.

## Current execution

Five shared repairs to existing gameplay are verified in focused comparisons:

1. Synchronize every reaction controller with the host's hitstop countdown,
   including floorbounce releases. Original `00499980` reads and decrements
   the single live slot `34`; it must not restart a second cached pause.
2. Publish vertical velocity after all immediate impact records (`0049A7F0`).
   Ordinary `s.Hit` records clear incoming scratch `9F` too.
3. Admit grounded projectile reactions using the incoming stance (`0049E470`),
   before temporary positive `9F` is cleared by the selected hurt record.
4. Keep deferred helper displacement separate from absolute carrier position.
   Operation child 24 previously added its spawn origin to the victim. Original
   `0049B7CB`, `004984B0` and `0049C7B0` preserve X 1941.500244140625 through
   ticks 66–68 in the P1 right-facing mirror case. Hash the new optional delta
   for rollback alongside the existing attachment position.
5. Keep child reads of owner hitstop in the original pre-contact phase. The
   `0058C040` actor loop precedes the `0058E260` contact scan. The deferred
   effect pass previously exposed a pause written by that later scan to Avery.

The first frozen replay of the immutable bot-gameplay trace measured 19,544
non-Filia cases, 3,074,736 frames, **402 gameplay differences**, zero rollback
differences and eight dependent low-meter grade changes. The grade changes
were not eight extra gameplay differences. Evidence: `frozen-roster/summary.json`.

Focused comparisons now resolve all 402 scenarios: **330 matched actions and
72 equal original misses**, 102,732 frames and zero rollback differences.
This aggregate combines candidate 3 for 336 cases, candidate 5 for 24 Operation
cases and candidate 7 for 42 Peacock cases. It does not substitute for the
final full replay. Reports are `reaction-native-3/`, `reaction-native-late-3/`,
`operation-native-5/` and `peacock-remaining-native-7/` under
`build/remake-completion/`; each candidate has a separate binary manifest.

Candidate 7's completed checks are:

| Check | Result | Evidence under `build/remake-completion/` |
| --- | --- | --- |
| Filia frozen replay | 622/622; 99,792 frames; zero case-order differences | `filia-reactions-7/report.json` |
| Shared frozen regressions | 1,208/1,208; 147,464 frames; zero gameplay, rollback or grade differences | `frozen-regression-7/summary.json` |
| Peacock focused original comparisons | 42 agree: 34 matched actions, eight equal original misses; 14,468 frames; zero rollback differences | `peacock-remaining-native-7/peacock/report.json` |
| Original Umbrella Bite chains | 4/4; 1,440 frames; restored playback agrees | `bite-chain-7/report.json` |
| Original Valentine air throws | 8/8; 1,416 frames; restored playback agrees | `air-release-7/valentine/report.json` |
| Original release/timer contracts | 20/20; original executable only, unchanged by later host edits | `reaction-timer-original.json` |

Filia's case-order check is not a rollback test. Three test-infrastructure
corrections remain separate from gameplay repair credit:

- Captured Filia velocity now reads the live capture bank instead of attachment
  displacement. All 15 earlier Fenrir observation differences are resolved.
- The original Peacock `Shot` fixture now executes `00499A61..00499AB2` against
  live slot `34`, including authored pause requests. The eight changed j.HK
  timelines must stay separate from the retained old frozen originals.
- Legacy original child fixtures explicitly seed `DAT_00C5EFE4` with one. The
  paired host trace had switched to zero. Restore the documented defaults,
  retain zero for Valentine's point probes, and allow explicit `S<seed>` input.
  The remaining 34 Peacock differences disappeared with matching setups.

The final trace is pinned in `reaction-candidate-7/manifest.json` (trace SHA-256
`2e0eac231c29027e6ecf787c0318a345e0fd31696f0e870077cdb783a1232ce7`).
Its full frozen roster replay completed in `frozen-roster-7/`: 19,544 cases,
3,074,736 frames, 16 raw frozen-reference differences, zero rollback differences
and zero unexplained grade changes. The eight j.HK and eight late Wish Maker
differences are explicitly reconciled with corrected original timelines in
`reference-reconciliation-7.json`. It verifies identical case inputs, the same
candidate binary, all 17 report hashes, and the focused original evidence.
Including Filia, **20,166 combat cases / 3,174,528 frames** and **1,208 shared
regressions / 147,464 frames** have zero unexplained differences. The raw
historical differences remain visible; no frozen original was overwritten.
The superseded candidate 5 full replay finished all 19,544 cases and 3,074,736
frames: 50 frozen-reference differences (42 Peacock and eight Umbrella late
Wish Maker), zero rollback differences and zero unexplained grade changes.
All eight Wish Maker cases agree with the newer original fixture on candidate 7
(2,456 frames, zero rollback differences). An isolated fixture comparison
reproduced the frozen P1 mirror timeline exactly with the old capture function.
The current fixture differs on 16 frames: at release tick 280 the original
`00498ED1..00498F2C` sees stun 16 after the child releases its victim, then
decrements it. The old fixture visited stun before the deferred child update,
saw zero, and lost that decrement. Recovery consequently entered move 299 at
tick 286 instead of 285. The original `0058C09B` captor/victim traversal and
`00498AE0` update-before-stun ordering prove the current schedule. Evidence:
`wishmaker-clock-{current,legacy}.json`, `wishmaker-native-7/umbrella/report.json`
and `wishmaker-reconciliation.json`. These are reference-fixture corrections,
not additional gameplay repair or new implementation credit.

The full Windows Release build passed with exit code zero. The initial two-worker build was
intentionally interrupted after completed target 26/117 and resumed with six
workers after confirming available memory. Preserve `build-all-7.log` and
`build-all-7-resumed.log`; the interruption is not a compiler failure. After
successful completion, 92 binaries and 351 source files were pinned in
`verified-build-7/`; its trace matches candidate 7. Build evidence is
`build-result-7.json`. All **164 registered CTests passed** in 784.47 seconds. The corrected
**216/216 bot matches passed**, with 1,635,366 ticks and 19,440 rollback ticks.
All 216 telemetry tapes passed the freeze/resource audit with zero findings.
Results and hashes are pinned in `validation-result-7.json`; retain `tests-7.log`,
`tests-7.xml`, `matches-7.log`, its shard manifest and `audit-7.json`.
The previous accepted bot results remain baseline history and are not
validation of these new source changes.

New gameplay implementations in this task: **zero**. Existing gameplay paths
repaired: **five**. New move destinations and engine APIs: **zero**. Scenario
counts are verification coverage, not function implementation counts. The
five missing menu flows and all broad acceptance requirements remain open.
The machine ledger is `docs/checkpoints/remake-completion.json`.

## Controls integration foundation (historical checkpoint)

Two newly ported input-consumption functions, `004544B0` and `004545B0`, are in
`src/original_controls_input.hpp`. They matched **32,864** complete original
executions: 2,688 pad cases, 512 analog fallbacks, 21,600 keyboard cases and
8,064 action-bank/ownership cases. The native fixture also executes the original
lookup, singleton, mode queries and analog reader without input-service stubs.
Evidence: `build/remake-controls/input-original.json`; reproduction:

```powershell
& build/remake-controls/build-input.cmd
python -X utf8 -B scripts/compare-controls-input.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/remake-controls/original-controls-input-test.exe --module-dir output/native-compare-deps --report build/remake-controls/input-original.json
```

At this checkpoint these were **two new function bodies, integration pending**. The later live-integration results below supersede that pending status. They are separate
from the five repaired gameplay paths and from the existing Controls capture,
mapping, labels, macro and default helpers. The new reader is not yet connected
to the live controller/keyboard adapters, Controls screen or persistence, so
the Controls flow remains missing and this is not gameplay acceptance credit.
The standalone build leaves the running gameplay build's sources unchanged.

`src/controls_profile.hpp` now composes the existing original capture/mapping,
macro, restore and table-publication helpers with the new input readers and a
Rough Cut profile file. Fresh profiles use original defaults. Explicit preview
migration preserves the previous two-player keyboard and controller layout.
The standalone Windows test passed capture-to-input key swapping, macros,
right-stick assists, opposite-direction handling, both players across reload,
Restore Defaults, replacement of an existing save and rejection of a truncated
file without changing live bindings (`build/remake-controls/profile-test.log`).
This is a new host integration component, **not an additional recovered native
function**, and is not yet attached to the live menu/input callbacks. Authored
UI, SDL conversion, hardware and Linux checks remain open. Build it with
`build/remake-controls/build-profile.cmd`, then run
`build/remake-controls/controls-profile-test.exe`.

The SDL/native-slot adapter and its focus/capture guard passed the expanded
profile tests (`build/remake-controls/device-candidate-2/manifest.json`).
The two earlier profile/device results are retained as history. This adds host
integration coverage, not another native function body. Live integration is next.

## Controls live candidate 2

The Controls action now opens the original 23-row, two-pane desktop screen.
The host connects existing capture, swap, Config All, macro editing, glyph,
Restore Defaults and table-publication ports to the profile and device reader.
Keyboard, controller, loading-choice, credits and online input consume the
edited tables. Accept writes the separate Rough Cut controls profile.

The Windows build passed. **Six focused tests passed** in 45.43 seconds:
original Controls helpers, profile/capture/persistence, live Controls plus
controller integration, settings, loading/intros and online input. The live
test opens the action through Help, loads and renders the authored assets,
rebinds LP, saves/reloads it and verifies a released short tap still produces
exactly one gameplay edge. Source, six executables, logs and the inspected
render are pinned by `build/remake-controls/validation-live-2.json`.

The two new native reader bodies are now integrated. This adds host screen
and device wiring, **not additional recovered native-function credit**. The
Controls flow is reachable but its full acceptance remains open. Four other
menu flows remain unavailable; the initial five-flow inventory is preserved.
Candidate 3 passed its Windows build and all six focused tests in 48.94
seconds (`validation-live-3.json`). It adds remapped menu/Start/Select commands,
sided modifier keys and a layout correction. Original `00675FE0` copies the slot's absolute
position through `006AE310`; nesting the row beneath the slot had applied the
50-pixel pivot twice. These are repairs within the new integration, separate
from the five existing gameplay repairs. Hardware and Linux checks remain open.


The expanded candidate 4 profile test passes all sixteen Config All actions,
duplicate rejection, shortcut replacement/accumulation/clear and release gates.
The first pane is active on entry, as in `006832A0`; closing the unused second
pane cannot close it. Save failures keep the editor open. The live host now
waits for the authored pane-outro duration before returning, with closed panes
ignoring further inputs. The full Windows build passed. Its first **165-test** run completed in
305.00 seconds with 158 passing and seven failing legacy keyboard fixtures:
Cerebella, Peacock, Parasoul, Ms. Fortune, Painwheel, Versus and movement.
Original `0052FFE0` leaves the second keyboard's directions and LP unmapped;
these fixtures pressed the old preview bindings without configuring them.
The original defaults comparison passed **3,280 cases with zero mismatches**
(`defaults-native-4.json`). All seven fixtures now explicitly select the
preview layout, preserving their combat assertions and the runtime defaults.
Their rebuild and final full-suite rerun were pending at this checkpoint; the accepted result is recorded below. Candidate 4's failed
run and inspected live Controls render remain pinned in `validation-all-4.json`. Prior full
164-test / 216-match validation remains pinned separately. Linux key conversion
changes are source-only so far: the installed Docker engine was stopped; starting
the desktop has not yet exposed a usable engine. Linux and hardware acceptance
are not credited. In-game Controls entry and device-style behavior remain open.


## Preview 12 publication

The user requested publication of this pass and a new preview. Prepare
`0.1.0-preview.12` on `codex/preview-12`, using the existing Windows and Linux
release jobs for branch validation. Publish the release tag after the corrected
local tests and both package checks pass. The workflow publishes both installers
together with checksums and the completion checklist. Publication does not close
unresolved remake acceptance requirements.


## Controls full-suite acceptance and Preview 12 preflight

Candidate 6 passed the complete **165/165 Windows CTests** in **353.35 seconds**,
with zero failures or skips. All seven legacy keyboard fixtures now explicitly
configure their old preview layout. The interrupted candidate 5 run caught an
editing error that commented out Painwheel's asset-load call; restoring that
call changed only its test executable. No runtime source changed during these
fixture repairs. `validation-all-5-interrupted.json` preserves that diagnostic.

The full build is current. Candidate 6 pins 93 binaries and 355 source files in
`build/remake-controls/verified-build-6/`; default build targets are distinguished
from retained `EXCLUDE_FROM_ALL` observers. All source and binary hashes were
checked after the full suite. `validation-all-6.json` records its logs, JUnit,
native checks and render. The render is byte-identical to the inspected candidate
4 image. The two native reader implementations and five existing gameplay
repairs retain their separate counts; the seven fixture corrections add neither.

[Preview 12 preflight](https://github.com/Anonnie04/skullgirls-rough-cut/actions/runs/52451353823)
passed on source `cc70c3b2feffd38dbff907348dce9d21606045cc`: 28 Windows CTests,
29 Linux CTests and 11 Linux launcher tests, plus both package checks. This
supersedes the earlier Linux source-only build status, but establishes no full
Linux gameplay, real-device or graphical acceptance. The downloaded Windows
installer passed local silent install, real-data path validation, missing-path
rejection and uninstall. Original archive sizes/timestamps were unchanged;
this is not a full archive-content comparison. The publication receipt is
`docs/checkpoints/preview12.json`. Final notes and ledger changes are documentation
only; the release tag workflow validates and publishes both platform installers.

## Preview 12 published

[Preview 12](https://github.com/Anonnie04/skullgirls-rough-cut/releases/tag/v0.1.0-preview.12)
is published from `8764a7fa24bcd648609570f062fbb0b9bc7ebcaa`.
The [tag workflow](https://github.com/Anonnie04/skullgirls-rough-cut/actions/runs/52452471787)
passed 28 Windows CTests in 9.13 seconds, 29 Linux CTests in 3.21 seconds,
11 Linux launcher tests, both platform package checks and both GHCR uploads.
The four public downloads were fetched and checked against their sizes and
SHA-256 digests; installer hashes also match the published checksum file.
The downloaded checklist matches the tagged source. Full publication details
and file hashes are in `docs/checkpoints/preview12.json`.

These final tagged artifacts have separate receipts from the branch preflight
installer and its local real-data smoke check. This publication closes the
release-delivery step only; full platform, gameplay and hardware acceptance
remain open. The release tag is unchanged by this documentation receipt.

## First quick-win batch

At the user's request, prioritize easy acceptance work before the larger
Controller Remap implementation. The [batch ledger](completion-quick-wins.md)
closes eight bounded milestones: seven verify existing behavior, while one
contains two existing host input repairs. Unmapped keys no longer retain old
menu commands; unrelated keys and empty macros cannot latch Credits acceleration
after a held attack is released. Original `004587A0` and `0060AE10` supplied the
relevant input behavior. There are zero new native bodies or move destinations.

The Windows build and **7/7 focused CTests** passed in **55.77 seconds**.
Immutable controller/settings binaries also passed **4/4 executions** across
both original depots, and both Controls renders were inspected. The public
Preview 11-to-12 upgrade retains settings, Controls and lesson files and data
paths; the final installed CLI validates each depot and rejects a missing path.
An initial harness failure used unsupported `--game-data`; the corrected
positional-directory run supplies the actual missing-path proof and qualifies
the earlier preflight negative-path claim. Application packaging was unchanged.

`docs/checkpoints/completion-quick-wins.json` pins 356 source snapshots, eight
binaries, logs, original archive identities, diagnostics and upgrade evidence.
The previous full 165-test and 216-bot receipts remain separate. Four missing
menu flows and all 26 broad acceptance scopes remain open. Next, continue the
original Controller Remap shared assignment path and remaining Controls entry,
device and platform requirements. These source changes follow Preview 12 and
have not been published in another release.

## Controller Remap and ninth bounded milestone

Help Controller Remap now opens the original `Controller_Choice` view and
publishes assignments into the shared menu/gameplay input path. The native
reference chain is `00655200` → manager mode 20 → `00581230` → `005844E0`, with
complete fallback/publication helper `0057BCE0`. Mode-21 return is traced through
`006526A0`; UI label/animation messages use `00652B00`.

New credit is **one complete native helper, one recovered decision component
and one newly reachable menu flow**. The second component excludes presentation,
speech and asynchronous scene cleanup from its native comparison. All **5,148
native cases match**. One existing host path is repaired separately: a controller
replaced between polls releases old input and must return to neutral. Existing
Controls/settings/loading/online consumers are verified, not counted as new code.

The final candidate-3 Windows build passed **8/8 focused CTests in 32.78 seconds**
and **4/4 additional depot executions**. Both final remap renders were inspected;
existing Controls renders remain byte-identical to the accepted quick-win images.
The [receipt](checkpoints/controller-remap.json) pins **359 source files and nine
binaries**, native comparison details, diagnostics, logs and images. Candidate 1
caught a label-subtree error; candidate 2 passed input checks before a visual
long-name adjustment. Both histories are retained.

Q09 brings the bounded quick-win total to **nine**. The initial missing-flow
inventory is now **three**: Official Art Gallery, Replay Theater and Tournament
Mode. Controls and Help remapping are reachable with remaining context/hardware/
Linux/presentation acceptance. All 26 broad gates remain open, and no move
destination counts change. The prior full-suite and 216-bot receipts remain
separate; no new release has been published for this development pass.

## Offline pause Controls and tenth bounded milestone

Q10 connects the existing editor to shared offline pause entry. The original
chain is `0066FBB0` → `0067D120` → `005A3F00` → `005D5440` → `0066CC40` →
`006832A0`. Player-two entry selects kind 16 at `005D6979`, which activates the
correct pane and lets the existing `0067D380` composition close its untouched
partner. Gameplay Controls uses the original seven-frame clips and local-pane
coordinates, while keeping logical owner labels and binding banks separate.

New implementation credit is **one recovered context decision component and
one shared reachable flow**, with **zero new complete native bodies or move
destinations**. Capture, saves, device remapping and mode progression are
existing behavior verified. All **7,920 native cases match**. The accepted
candidate-3 build passes **13/13 focused CTests in 69.71 seconds** and **8/8
additional executions** across both Windows depots. The [receipt](checkpoints/controls-contexts.json)
pins **362 source files and 14 binaries**. Candidate 2's narrower checks passed
before original entry tracing found the missing player-two activation flag;
its evidence remains preserved separately.

The [context ledger](controls-contexts.md) records the exact live cases,
render inspections, reproduction and remaining scope. The original in-game
How to Play artwork/settings subset, character-select/online Controls entry,
tutorial pause layout, hardware and Linux acceptance remain open. There are
now **ten bounded quick-win milestones**; all 26 broad gates remain open.
The earlier full-suite and 216-bot evidence is not a rerun of this binary.
Preview 12 remains the published release.

## Authored in-game Help and paused Settings

Q11/Q12 close two more bounded milestones, for **twelve total**. The original
`HelpScreenInGame` chain, `PauseOptions` view and `optionsInGame.ini` now provide
authored How to Play and the paused Settings subset. `005B2470`'s paused defaults
preserve match rules, language, voices and Controls. The shared `006B5D60` layout
supports authored newlines and wrapping. The [ledger](ingame-help-settings.md)
records the full original routes and remaining UI/hardware/platform scope.

New credit: **two shared reachable flows and three recovered behavior/layout
components**. Existing repairs: sprite UV flip bits (`006B4A40`) and normalized
MP cancellation (`004587A0`). No complete native function body or move destination
is newly counted. Existing Controls, persistence, remapping and mode behavior
remain separate verification credit.

The accepted candidate-3 Windows Release build passes **169/169 CTests in
629.17 seconds**, with zero failures/skips, and **8/8 additional depot runs**.
All **13,290 native comparison cases match** against its frozen binaries.
The [receipt](checkpoints/ingame-help-settings.json) pins **368 source files and
97 binaries**; all nine inspected render fixtures match between `data01` and
`data02`. Existing Controls/Remap images also match Q10 byte-for-byte.

Candidate 1's overflowing text and candidate 2's sprite border defect are
preserved alongside the final fixes and original-function references. This
new full-suite checkpoint is separate from the earlier 216-bot matrix, which
was not rerun for this UI pass. The 1,630 active / 14 original-inactive /
zero unresolved destination counts remain unchanged; all 26 broad gates remain
open. Preview 12 remains the published release.

## Local Controller Choice and Tournament setup/rules

Q13/Q14 close two more bounded milestones, for **fourteen total**. Both Local
Versus and Tournament now reach the original mode-18 Controller Choice.
Tournament forces the two-player button check, fixed round/clock rules and
twenty-frame Start hold. Original `006526A0` and `00653420` traces establish the
return loop: generic match exit reopens Controller Choice, and cancelling that
choice clears tournament mode. The [ledger](tournament-mode.md) records the
full reachability chain and remaining select/pause/hardware/platform scope.

New credit: **one reachable Tournament flow, one complete predicate
(`0044EA30`) and three recovered decision components**. The Local Versus entry
is **one repaired existing host path**. Existing assignment/capture/save,
selection, clock/round/result and other full-suite code are verified separately.
There are zero new move destinations.

The accepted candidate-5 Windows Release build passes **170/170 CTests in
628.28 seconds**, with zero failures/skips/disabled tests, and **4/4 additional
depot executions**. All **19,360 native comparison cases match**, with
**sixteen separate native-only return traces**. The [receipt](checkpoints/tournament-mode.json)
pins **371 source files and 98 binaries**. All four inspected fixture images
match across `data01`/`data02`; Controls/Remap also match the previous accepted
checkpoint. Earlier candidates remain preserved, including the unmapped-Start
test fixture and the corrected generic-return assumption.

The initial missing-menu inventory is now **two**: Official Art Gallery and
Replay Theater. Next, group Gallery with the original Story/Arcade completion
records and unlock/viewed persistence before its browser/viewer integration.
Read-only catalog reconnaissance found 1,111 entries, including 181 cutscenes;
this is planning evidence, not an accepted Gallery implementation.

The 1,630 active / 14 original-inactive / zero unresolved destination counts
are unchanged. The overall missing-runtime-function count remains unknown;
all 26 broad gates remain open. The 216-bot matrix, Linux/hardware acceptance
and published Preview 12 were not rerun or republished by this checkpoint.

## Completion records and Gallery foundation

Q15 closes the fifteenth bounded milestone. Marked Story, Arcade and Survival
victories now persist to host-owned progress storage, with retained pending
writes and retry on failure. The [ledger](gallery-progression.md) separates
**three new recovered components** (completion decisions, Gallery tags and
Gallery catalog/counts/unlocks/viewed reading) and host storage/adapters from
existing route/encounter/round/credits verification. No complete native body,
move destination or new reachable menu flow is added.

The accepted candidate-1 Release build passes **172/172 Windows CTests in
629.99 seconds**, six extra depot executions and **17,920 native comparisons
with zero mismatches**. The [receipt](checkpoints/gallery-progression.json)
pins 376 source files, 100 binaries and 230 evidence files. Both source and
binary hashes remain unchanged through the run. All eighteen Story completion
consumers receive settled-win fixtures; the live Filia KO remains distinct.

Gallery and Replay Theater remain the two unavailable initial menu flows.
Gallery's UI, viewed writer, BGM callbacks and full-unlock consumer are next,
sharing cutscene entry with the corrected Marie 300% Extras route. The
1,630 active / 14 original-inactive / zero unresolved destination accounting
is unchanged, and the overall missing-function count remains unknown. All
26 broad gates, current Linux and hardware acceptance remain open. The earlier
216-bot matrix and published Preview 12 have not been rerun or republished.

## Marie 300% and isolated Gallery movies

Q16 closes the sixteenth bounded milestone. The [route ledger](gallery-routes.md)
records **one new recovered full-unlock component** and shared Extras/movie
route infrastructure. **Two existing host repairs** correct Marie's route and
ASCII control-whitespace parsing; **one local original-script patch** uses
Hatworks' own commented animation alternative. Existing cutscene playback,
boss AI, health/clock rules, loss retry, round settlement, saves and credits
are separate verification credit. No complete native body, move destination
or reachable menu flow is added.

The final candidate-3 build passes **9/9 focused Windows CTests in 79.11 seconds**,
four depot executions and **18,496 native comparisons with zero mismatches**.
All 181 Gallery movies complete traversal, including the recovered Samson line.
The [receipt](checkpoints/gallery-routes.json) pins 378 sources and 11 binaries;
four inspected fixture images match across both depots. Four original-only
animation traces and eighteen tokenizer traces remain separate from host
comparison counts. Earlier failed candidates and the full 172-test checkpoint
are preserved.

Gallery and Replay Theater remain unavailable. Browser/viewer, viewed-state
writer, BGM selection, movie return and notification artwork are next. The
1,630 active / 14 original-inactive / zero unresolved destination accounting
is unchanged; missing runtime functions remain uncounted. All 26 broad gates,
current Linux and hardware acceptance remain open. Preview 12 and the earlier
216-bot matrix have not been republished or rerun.

## Official Art Gallery

Q17 closes the seventeenth bounded milestone. The [Gallery ledger](gallery-ui.md)
records **one new reachable menu flow and four recovered components**: selection,
viewer geometry, the eight-page viewed writer and BGM decisions. Host adapters
connect authored screens, configured input, transactional saves and movie return.
Two separate original-behavior corrections normalize cursor rows and retain the
final 87 viewed flags. Existing catalog/unlocks, asset readers, input, saves and
cutscenes are verification credit. No complete native body or move destination
is added; `/bigobj` is a separate build configuration fix.

The accepted full Windows Release build passes **175/175 CTests in 658.28
seconds**, six extra depot executions and **22,538 matching native comparisons**.
The [receipt](checkpoints/gallery-ui.json) pins 384 source files and 103 binaries,
unchanged through testing. Seven inspected images match across both depots;
930 full-size images, 147 thumbnail pages and all 88 BGM audio assets load.
Earlier failed candidates and the full-build compiler limit are retained.

Replay Theater is the one remaining initially unavailable menu flow. Gallery's
remaining original transition/text/notification details stay explicit in its
ledger. The destination accounting remains 1,630 active / 14 original-inactive /
zero unresolved, and the total missing-runtime-function count remains unknown.
All 26 broad gates, current Linux and hardware acceptance remain open. The
216-bot matrix and published Preview 12 have not been rerun or republished.
