# Completion quick wins

This work prioritizes small, verifiable requirements within the larger remake
goal. The eighteen checked items below are bounded acceptance milestones, not
eighteen newly implemented features or completion of the 26 broad gates.
Preview 12 remains the published release; the menu-binding correction below is
subsequent development work on `codex/completion-quick-wins`.

## First acceptance batch

- [x] **Q01 — Help Controls entry:** open the authored 23-row, two-pane editor,
  capture LP, render its assets, save and return after the authored outro.
- [x] **Q02 — Config All and shortcuts:** complete all sixteen actions, reject
  a repeated input, preserve release gates, and replace/extend/clear a shortcut.
- [x] **Q03 — Controls persistence:** preserve both players across reload,
  retain the preview layout through explicit migration, restore defaults,
  reject a truncated profile transactionally and keep failed saves editable.
- [x] **Q04 — Configured menu keys:** a removed LP or direction binding no
  longer acts as its old fixed menu command; configured second-keyboard Start
  still pauses/resumes Credits, and unrelated keys cannot latch fast-forward.
- [x] **Q05 — Help Movelist:** navigate all nineteen authored command lists
  without loading a fight, then return to the same Help entry.
- [x] **Q06 — Windows upgrade:** upgrade the public Preview 11 installer to
  Preview 12 without resupplying data paths; preserve settings, Controls and
  lesson files byte-for-byte, and retain those user files after uninstall.
- [x] **Q07 — Both original depot layouts:** the installed Preview 12 CLI
  accepts explicit `data01` and `data02`, and the current Windows Controls and
  settings/Help tests load both depots. Missing-path rejection remains explicit.
- [x] **Q08 — Preview 12 delivery:** both platform release jobs, package checks,
  GHCR uploads and the checksums of all four public downloads are verified.

Q01–Q03 and Q05 exercise existing implementation. Q04 repairs two existing host input paths: menu fallback and Credits held-key
ownership. It adds no recovered native function body.
Q06–Q08 verify existing packaging/data behavior. The upgrade harness and added
regressions are test infrastructure, not gameplay implementations. No residual
destination count changes: 1,630 active verified, 14 original-inactive, zero
unresolved.

## Follow-on milestone

The next bounded milestone is also complete:

- [x] **Q09 — Help Controller Remap:** open the original seven-slot screen,
  assign pad five and swap keyboard ownership, confirm/cancel, return to Help,
  and consume the assignments in menus and gameplay. Focus/reconnect guards,
  both Windows depot layouts and final renders are checked.

Q09 adds **one reachable flow**, **one complete native helper** and **one
recovered decision component**. Its 5,148 native cases have zero mismatches;
the final build passed eight focused CTests and four depot executions. The
[remap ledger](controller-remap.md) keeps this new implementation, the existing
device-replacement repair and existing-consumer verification separate. There
were nine bounded milestones across those two batches; no broad gate closes.

- [x] **Q10 — Offline pause Controls:** open the shared editor from paused
  Training, local Versus and CPU-match contexts, including player-two keyboard
  and simulated-pad ownership. Actual Story and Survival entry/cancel checks
  preserve their encounters. Bindings save and reach gameplay; untouched panes
  close together after the original seven-frame outro.

Q10 adds **one recovered context decision component and one shared reachable
flow**, with zero new complete native bodies or move destinations. All 7,920
native comparisons match; the accepted build passes thirteen focused CTests
and eight additional executions across both Windows depots. Existing capture,
persistence and mode behavior are verification credit. The [context ledger](controls-contexts.md)
records the remaining original Help/settings, other entry contexts, hardware
and platform work. The bounded milestone total is now **ten**.

- [x] **Q11 — Authored in-game How to Play:** open the original Help artwork
  and nineteen localized labels, retain its controller-release gate, dismiss
  through the combined accept/cancel inputs and return after reverse Intro.
  English, Spanish and Japanese fixture renders are inspected.
- [x] **Q12 — Paused Settings:** use the original eight-row subset and scoped
  Restore Defaults, preserve match rules/language/voices/Controls, save changes
  and return to the same paused Help entry. Actual Story and Survival encounters
  remain paused and unchanged through both new screens.

Q11/Q12 add **two shared reachable flows and three recovered behavior/layout
components**, with zero new complete native bodies or move destinations. Shared
sprite flip flags and Settings MP cancellation are two repairs to existing host
paths. Controls, saves, remapping and other consumers receive separate verification
credit. The [Help/settings ledger](ingame-help-settings.md) records **13,290
matching native cases, 169/169 passing Windows CTests and eight additional depot
executions**, pinned to 368 source files and 97 binaries. All nine inspected
images match across both depots. The bounded milestone total is now **twelve**;
the 26 broad gates remain open, and the previous 216-bot matrix is not a rerun
of this UI build.

- [x] **Q13 — Local two-player Controller Choice:** Local Versus and Tournament
  share the original both-sides-required entry, including keyboard/fifth-pad
  assignment, cancellation and simultaneous accept/cancel ordering.
- [x] **Q14 — Tournament setup and rules:** enter both-player button check,
  retain original round/clock overrides without changing saved preferences,
  hold configured Start for twenty frames to pause, and preserve the original
  reselection/Controller Choice return loop.

Q13/Q14 add **one reachable Tournament flow, one complete native predicate and
three recovered decision components**. The missing Local Versus Controller
Choice step is one repaired existing host path. Assignments, Controls,
persistence, selection, timing and results receive existing-verification credit;
no move destinations are added. The [tournament ledger](tournament-mode.md)
records **170/170 Windows CTests, four additional depot executions and 19,360
matching native cases**, plus sixteen separate native-only return traces.
Its 371 source files and 98 binaries are pinned; all four inspected images
match across both depots, and existing Controls/Remap renders also match Q11/Q12.
The bounded total is now **fourteen**. All 26 broad gates remain open.

- [x] **Q15 — Completion records:** marked Story, Arcade and Survival wins
  persist before ending/credits, retain pending writes after failure and
  preserve other saved records. All eighteen Story route consumers are checked.

Q15 adds **three recovered components**: completion decisions, Gallery tag
parsing and Gallery catalog/counts/unlocks/viewed-state reading. Transactional
storage and mode adapters are new host infrastructure. Existing traversal,
encounters, round settlement and credits are verified separately. There are
**zero new complete native bodies, move destinations or reachable menu flows**.
The [progression ledger](gallery-progression.md) records **172/172 passing
Windows CTests, six additional depot executions and 17,920 matching native
comparisons**, pinned to 376 source files and 100 binaries. Gallery's screen
remains unavailable. The bounded total is **fifteen**; all 26 broad gates remain open.

## First-batch reference and repair

Original `004587A0` reads the assigned keyboard bank through `004544B0` and
combines its configured direction, accept/cancel and other menu inputs. An
unbound physical A does not acquire LP behavior by retaining its key code.
The host `controls_menu_key` previously returned every unmatched raw key, so
the older menu consumers could still treat A as accept after LP was rebound
to Q. The regression reproduces that failure before the repair. Unmatched
keys now return no command, and Credits tries the second keyboard only when
the first produces no command. Existing Return/Escape host fallbacks and
already-normalized controller dispatch remain unchanged.

This is a repair to the host composition around recovered readers. It does
not newly implement all of `004587A0` or certify every menu packet/context.
The original executable identity remains
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
The prior reader comparison covered 32,864 cases with zero mismatches; the
current regression is a separate live host check.

The wider run then exposed a second Credits input defect: the host added an
unmapped key to its held set whenever any attack was already held. Releasing
the attack could leave fast-forward latched. Original `0060AE10` compares the
held key with configured attacks. The host now evaluates only the incoming
key through the existing input reader before retaining it. Regressions include
an unmapped key and an empty macro pressed while LK is held. This does not
claim full equivalence of the original multi-key scanner or device behavior.

## Upgrade reproduction

```powershell
./scripts/test-windows-upgrade.ps1 `
  -PreviousInstaller <preview-11-setup.exe> `
  -CurrentInstaller <preview-12-setup.exe> `
  -CurrentChecklist <preview-12-COMPLETION_CHECKLIST.md> `
  -Data01 <original-data01> -Data02 <original-data02> `
  -OutputDirectory <fresh-output-directory>
```

The harness refuses to replace an existing registered Rough Cut installation
and installs only into its fresh test directory. `upgrade-2/receipt.json` under
`build/completion-quick-wins/` records success: configured/data01/data02 exit 0,
missing path exit 1, upgrade and uninstall exit 0. Both public installer
digests were independently verified before execution. Original archive sizes
and timestamps were unchanged; this is not a full archive-content comparison.

The first attempt is preserved in `upgrade-1/`: it incorrectly passed
`--game-data`, which is not an application option. The documented override is
a positional directory. Fixing the harness made both depot checks pass without
changing the application. This also qualifies the earlier preflight smoke's
negative-path claim: that command rejected an unsupported option as a path;
`upgrade-2` now specifically proves rejection of the intended missing directory.

The final tagged Windows/Linux jobs passed 28/29 CTests respectively, plus
11 Linux launcher tests. Final public artifact identities and job links are in
[the Preview 12 receipt](checkpoints/preview12.json). The local upgrade uses
those final tagged installers, separately from the earlier branch preflight.

## Marie route and Gallery movie milestone

- [x] **Q16 — Marie 300% and isolated Gallery movies:** use the original Extras
  TOC, preserve intro/loss/retry/victory/ending/credits, persist all full-unlock
  records, and traverse all 181 Gallery movies without awarding Story progress.

The [route ledger](gallery-routes.md) records one new recovered unlock component
and shared route infrastructure, two existing host repairs and one separately
counted original-script patch. Existing playback, boss AI, round settlement,
saves and credits are verification credit. Nine focused CTests, four depot
executions and 18,496 native comparisons pass; four renders match both depots.
No complete native bodies, move destinations or reachable menu flows are added.
The bounded total is **sixteen**, with all 26 broad gates still open. Gallery's
browser/viewer, viewed writer, BGM UI and notification rendering remain next.

## Gallery menu milestone

- [x] **Q17 — Official Art Gallery:** browse all 36 categories and 1,111 entries,
  open all 930 images, select 49 BGM entries, persist viewed state and return
  from isolated movies to the same category/cursor and selected music.

The [Gallery ledger](gallery-ui.md) records **one new reachable flow and four
recovered components**, with zero new complete native bodies or move destinations.
Two original-behavior corrections address invalid cursor rows and the catalog's
final 87 viewed flags; existing catalog, input, asset readers, saves and movies
are verified separately. A separate `/bigobj` build fix resolves MSVC's section
limit in the movement test. The full build passes **175/175 CTests**, six extra
depot executions and **22,538 native comparisons with zero mismatches**.
The receipt pins 384 source files and 103 binaries; seven inspected renders
match across both depots. The bounded total is **seventeen**, with all 26 broad
gates open. Replay Theater is the one initially unavailable menu flow remaining.

## Replay foundation milestone

- [x] **Q18 — Replay file and control components:** original packet/binary
  formats, setup metadata, control decisions and host paired-file storage pass
  the bounded [foundation checks](replay-foundation.md).

Four recovered components and local storage are new; the existing encounter
reader is verified separately. The frozen component target passes one focused
CTest and **9,273 native comparisons with zero mismatches**, with 388 source
files and one binary pinned. No application/menu integration or full-suite
rerun is claimed. The bounded total is **eighteen**; Replay Theater and all
26 broad gates remain open.

## First-batch accepted build and checks

The Windows application and affected tests rebuilt successfully. All **7/7
focused CTests** passed in **55.77 seconds**: runtime-data,
original-controls, controls-profile, controller-moves, settings-moves,
intro-moves and netplay-moves. A further **4/4 test executions** ran the
immutable controller/settings binaries against both `data01` and `data02`.
Both Controls renders were inspected. The eight pinned core/UI/FOIT archive
identities differ between the depots; neither run substitutes for Linux execution.

The [machine receipt](checkpoints/completion-quick-wins.json) pins logs,
diagnostics, source and binary identities. All 356 source snapshots and
8 binaries still match after testing. Candidate 1's Credits failure and the
interrupted candidate 2 build are retained separately; candidate 3 is accepted.
The earlier complete 165-test suite and 216-bot matrix remain separate build
receipts. This pass did not rerun either full bank.

The eight closed milestones include **seven existing-behavior verification
items and one input milestone with two repaired existing paths**. There are
**zero newly recovered runtime functions or gameplay destinations** in this
batch. The reusable upgrade check is new test infrastructure.

## Still open

Replay Theater now has a [development implementation](replay-ui.md), with
chooser/playback controls and application recording enabled. Its online,
compatibility, full presentation and platform acceptance remain open; this
does not add Q19 or change the eighteen accepted milestones.
Gallery has the bounded functional
acceptance above; original transitions, localized/device-specific help and
unlock notification presentation remain in its ledger. Tournament now has
the bounded entry/rules acceptance above; original select/pause timing and the
hold-progress artwork remain in its ledger.
Help Controller Remap, offline pause Controls, authored How to Play and paused
Settings now have the separate follow-on acceptance recorded above. Controls
still needs other original entry contexts, device-style selection and
hardware/platform acceptance. Both-depot Windows tests do not
establish Linux gameplay, graphics/audio/controller hardware parity, corrupt
archive handling, or complete save compatibility/progression. Full combat,
team, network and mode acceptance remain in the main checklist.
