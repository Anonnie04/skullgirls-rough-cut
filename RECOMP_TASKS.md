# Rough Cut work queue

The [completion checklist](COMPLETION_CHECKLIST.md) defines the project scope.
The target is observable behavior using the installed game data on Windows
and Linux. Steam integration is outside that scope. A passing test covers
only the situations it exercises.

## Current work

**Paused after [local check 20](docs/polish-20.md).** The desktop shortcut
launches that verified build. [The checklist](COMPLETION_CHECKLIST.md#current-verification-pass)
separates it from the next batch. The [Preview 14 release](https://github.com/Anonnie04/skullgirls-rough-cut/releases/tag/v0.1.0-preview.14)
uses this source. Its [publication receipt](docs/checkpoints/preview14.json)
records the downloads and upgrade tests.

### Resume from the check 20 desktop build

Nine local patches passed a combined dry run against check 20. The combined
code has **not** been built or installed. The local folder `build/polish-21`
holds `handoff.json` with patch order and hashes, plus `preflight.patch`
with all 13 affected files. Keep this folder through the next build.

- Recheck the manifest against `build/polish-20/source.json` and the working
  files before applying the combined patch once. Leave the experimental
  Dahlia patch out. Check how older unnamed offline replays select IPS
  rules when their version matches the current build.
- Run the controller, voice, mixer, lobby, replay and lesson tests together.
  Finish Story, Arcade and roster regressions for the Gallery changes.
  The four-second notice duration is provisional. Then repeat the Windows
  release suite, the second data layout checks and affected playthroughs
  before replacing the desktop build.
- Tutorial 42 passed 65 steps and saved at update 28,521 in both isolated
  runs. See `build/polish-14/trial-play/next/retina-audit.md`.
  Tutorial 43 stopped at Counter, Strike! with 55 of 56 objectives credited
  in the latest attempt. Tutorial 44 and the remaining paths are open.

### Earlier verification

The [current comparison notes](docs/polish-01.md) cover both Windows data
layouts. The Arcade loss prompt, Peacock contact and landing, result sounds,
replay identity, Boardwalk animation and local clock checks now have focused
evidence. [Local check 20](docs/checkpoints/polish-20.json) passed 185/185 Windows
tests and is staged at the desktop shortcut. Local check 02 passed
the earlier 181-test suite and 15 additional checks on data01. The wider
combat bank, reserve rows, settings migration and save warnings have
bounded checks in the [local receipt](docs/checkpoints/polish-01.json).
The [second pass](docs/polish-02.md) covers CPU case independence, replay
pause visibility, lesson controls, Challenge presentation, the end of Story,
selection sounds, multiplayer reconnects and animated stages. The extended
route runner now checks both the encounter states and lesson starts.

[Check 05](docs/polish-05.md) covers Challenge music and save recovery,
Controls profiles, the replay cursor and online loading.
[Check 06](docs/polish-06.md) verified Arcade credits audio and reviewed
the combo counter and menu footers. [Check 07](docs/polish-07.md) restored
the city and spotlights. [Check 08](docs/polish-08.md) restored the city fade
after mode exits, fixed duplicate Voice Settings actions and saved 21
tutorials and seven trials. [Candidate 09](docs/polish-09.md) isolated a late
tag-in crash, a lesson input lock and inconsistent AI timing.
[Check 10](docs/polish-10.md) covers the repair, both CPU matrices,
two further tutorial saves and mixed keyboard and controller input
in Gallery and Credits. [Check 11](docs/polish-11.md) restores the Drama
gauge, corrects IPS and Drama escapes in the scripted lessons and
checks 259 named steps across 31 saved paths.

[Check 12](docs/polish-12.md) covers the Versus handoff to Player 2,
Exit confirmation and spectator audio across replacements. Each data
layout passed the focused checks and the extended route and CPU runs.

[Check 13](docs/polish-13.md) fixes progression after Marie's first
Story fight, stuck recovery after hits and rolls, Eliza's enhanced
health limit, objective scrolling and input overlap across menu
transitions. Both layouts saved 33 keyboard paths, including
Tutorials 20 and 25. The 216 CPU traces match across layouts and the
review (local file `build/polish-13/cpu/audit.json`) accounts for the first
changed tick in 102 matches relative to check 12.

[Check 14](docs/polish-14.md) covers Story and Arcade input, Gallery
and settings recovery, the exit from sliding hitstun, repeated pause
sounds and Challenge 22. Both layouts matched on all 18 Story route
traces and 216 CPU matches. The keyboard tests saved 34 lesson and
trial results across 287 steps.

[Check 17](docs/polish-17.md) covers the boss reaction voice,
Controls, Gallery, Replay, Training and save recovery.
[Candidate 18](docs/polish-18.md) cleared all 26 Challenges, finished
all 18 Story routes, passed 184 Windows tests and saved 54 lessons.
A full CPU fight stranded a victim after Bite Grab, so this build was
held back. [Check 19](docs/polish-19.md) includes the correction and
adds that match to CTest. It passed 185 tests, the paired CPU run and
[all 26 Challenge wins](docs/challenge-coverage.md). Continue the
[62 open lessons](docs/lesson-coverage.md), layout checks and
real-network checks. The staged executable is recorded in the receipt.
Network, Linux and physical device acceptance remain open.

## Preview 13 history

The Windows and
Linux downloads are verified; the local full suite passes 181/181 tests. See the
[release receipt](docs/checkpoints/preview13.json) and [resume checkpoint](docs/checkpoints/preview13-break.md).
No remaining broad requirement is marked complete by this publication.

**User-reported Black Dahlia result/sonar (29 December):** repaired the authored
outro handoff, prop owner context and chair/body ordering; retired stale combat
controllers at results and added a local bomb-End cleanup for the indefinite
result screen. Both depots pass 28 native outro cases and 12 bot matches each.
See [scope, original references and validation](docs/dahlia-user-report-2026-12-29.md).
No new move destinations are counted. The Arcade continue screen was still
missing in Preview 13. [Check 01](docs/polish-01.md#arcade-loss) added it.

**User-reported Peacock super (29 December):** the reported executable is the
older 14 December Win32 build. Fresh checks on the current verified executable
confirm the primary beam at distance and reject 32 invalid/mashing input cases
in agreement with the original. One shared close-range barrage contact-order
discrepancy remained in four configurations until [check 01](docs/polish-01.md#peacock). The [report and exact scopes](docs/peacock-user-report-2026-12-29.md)
separate existing behavior verified from new diagnostic coverage; no gameplay
implementation or repair is counted. The full remake task remains paused at
the user's request; the active-work descriptions below are historical scope.

**Earlier project scope** The user requested completion of the
remaining supported functionality. The [current task](docs/remake-completion.md)
starts from the accepted [bot-gameplay checkpoint](docs/bot-gameplay-handoff.md),
revalidates shared runtime behavior and groups actual gaps across combat,
modes, menus, presentation, networking and platforms. Its ledger keeps new
implementations, repairs and existing verification separate. Historical pause
and gameplay-deferral notes below are superseded by this authorization; their
evidence and unresolved requirements are retained.

**Quick wins first.** The [current acceptance batch](docs/completion-quick-wins.md)
groups small Controls, persistence, Help, data-layout and packaging checks.
Preview 12 is published; its final downloads and both platform jobs are verified.
The public Preview 11 to 12 Windows upgrade preserves the user's local files.
All eight bounded milestones passed: seven focused CTests, four additional
Controls/settings executions across both original depots, and the upgrade.
Two existing host input paths were repaired (stale menu-key fallback and Credits
acceleration ownership); zero native function bodies or gameplay destinations
were added in that first batch. **Q09 now adds Help Controller Remap**, taking
the bounded milestone total to nine. The [remap ledger](docs/controller-remap.md)
records one complete native assignment helper, one recovered decision component,
one working menu flow and a separate existing-device replacement repair. Its
5,148 native cases have zero mismatches; the final build passes eight focused
Windows tests and four depot executions. At Q09, three initially missing menu
flows remained: Official Art Gallery, Replay Theater and Tournament Mode. Broader
Controls/remap contexts and platform acceptance remain open.

**Offline pause Controls** is the tenth bounded milestone. Its shared entry
uses the original owner/activation branches and gameplay assets. The
[context ledger](docs/controls-contexts.md) records 7,920 matching native cases,
thirteen passing focused Windows tests and eight depot executions. New credit
is one decision component and one shared flow; existing capture, persistence
and mode behavior remain separate verification credit. The follow-on below
handles the original in-game Help artwork/settings subset; other entry contexts
and broad acceptance remain open.

**Authored in-game Help and paused Settings** close Q11/Q12, bringing the
bounded milestone total to twelve. The [shared ledger](docs/ingame-help-settings.md)
records two new reachable flows and three recovered behavior/layout components,
plus separate repairs to sprite flip flags and Settings MP cancellation.
The final frozen Windows Release build passes **169/169 tests**, eight additional
depot executions and **13,290 native comparisons with zero mismatches**.
Its 368 source files, 97 binaries, logs and nine inspected cross-depot images are
pinned. Existing Controls, persistence, remapping and mode behavior are verified,
not recounted as new implementations. No move destination count changes; all
26 broad gates remain open. The earlier 216-bot evidence remains separate.

**Local Controller Choice and Tournament setup/rules** close Q13/Q14, bringing
the bounded total to **fourteen**. The [tournament ledger](docs/tournament-mode.md)
records one new reachable flow, one complete native predicate (`0044EA30`),
three recovered decision components and the separate Local Versus entry repair.
Existing assignments, Controls, persistence, selection and match consumers are
verification credit. The frozen candidate-5 build passes **170/170 CTests**,
four extra depot executions and **19,360 native comparisons with zero
mismatches**, plus sixteen native-only return traces. It pins 371 source files
and 98 binaries; all four inspected screens match across both depots.
Only **two** of the initial missing menu flows remain unavailable: Official
Art Gallery and Replay Theater. Gallery's next shared blockers are completion
records, unlock/viewed persistence and the browser/viewer. No move destination
counts change; all 26 broad gates remain open. The previous bot matrix and
published Preview 12 remain separate checkpoints.

**Completion records and Gallery foundation** close Q15, bringing the bounded
total to **fifteen**. The [progression ledger](docs/gallery-progression.md)
records three new recovered components plus transactional save infrastructure;
existing Story/Arcade/Survival traversal, rounds and credits are verified
separately. The frozen build passes **172/172 CTests**, six additional depot
executions and **17,920 native comparisons with zero mismatches**. It pins
376 source files and 100 binaries. No complete native body, move destination
or menu-flow count changes. Gallery and Replay Theater are still unavailable;
all 26 broad gates remain open. Next, share Gallery's cutscene entry with the
original Marie 300% Extras route, then integrate its unlock/viewed writer,
browser/viewer and BGM callbacks. Native investigation has proved the current
Marie 300% host uses the wrong similarly named fight file and skips its route.

**Marie 300% and isolated Gallery movies** close Q16, bringing the bounded total
to **sixteen**. The [route ledger](docs/gallery-routes.md) records one recovered
full-unlock component and shared Extras/movie adapters, two existing host
repairs and one local original-script patch. Existing playback, boss AI,
round settlement, persistence and credits are verified separately. Candidate 3
passes **9/9 focused CTests**, four depot executions and **18,496 matching
native comparisons**. All 181 movies traverse; four inspected images match
both depots. Its 378 source files and 11 binaries remain unchanged. The prior
full 172-test suite and bot matrix remain separate. Gallery's browser/viewer,
viewed writer, BGM chooser and notification artwork are next; all broad gates,
Linux/hardware acceptance and the two unavailable initial menu flows stay open.

**Official Art Gallery** closes Q17, bringing the bounded total to **seventeen**.
The [Gallery ledger](docs/gallery-ui.md) records one new reachable flow and four
recovered components, with separate original navigation/viewed-page corrections
and existing input/catalog/asset/save/movie verification. The full Windows
Release build passes **175/175 CTests**, six depot executions and **22,538 native
comparisons with zero mismatches**. It pins 384 source files and 103 binaries;
all seven inspected renders match across both depots. The full-image sweep
loads 930 images, 147 thumbnail pages and 88 original audio assets used by the
49 BGM choices. A separate MSVC `/bigobj` configuration fix unblocks the large
movement test. **Replay Theater is the one remaining initially unavailable
menu flow.** Original Gallery presentation details, current Linux/hardware
acceptance and all 26 broad gates remain open. No destination counts change;
Preview 12 and the earlier 216-bot matrix remain separate checkpoints.

**Replay foundation closes Q18**, taking the bounded total to **eighteen**.
The [foundation ledger](docs/replay-foundation.md) separates four new recovered
components and host paired-file storage from the existing encounter reader.
The frozen component target passes one focused CTest and **9,273 native
comparisons with zero mismatches**. Its 388 source files and one binary are
pinned. No application rebuild, full-suite rerun or reachable flow is claimed.
Replay Theater and all 26 broad gates remain open.

**Replay Theater is now reachable in development.** The
[UI integration ledger](docs/replay-ui.md) connects the existing setup,
recording, playback and snapshots to Extras, configured controls and return.
Two new chooser/presentation components pass 2,060 native cases; 9,657 existing
replay cases also match. A separate recorder repair retains the applied CPU
intro choice. Both-depot CPU playback now passes all 108 roster/team rounds.
No additional complete native bodies or move destinations are counted.
The frozen Windows build passes **178/178 CTests in 367.12 seconds**, all
**216 human/CPU roster replay rounds** across both depots, and **11,717 native
component comparisons**. Its [receipt](docs/checkpoints/replay-ui-development.json)
pins 399 sources, 96 participating binaries and 63 evidence files. Existing
simulation/component verification is separate from the new UI and recorder repair.

**Next shared replay group:** rollback-safe online recording, per-build/asset
compatibility, imported-native rounds and full presentation/platform acceptance.
The original save, playback and caller references remain under
`build/remake-replay/reference/` and `build/remake-replay-runtime/ui-reference/`.
The accepted total stays eighteen and all 26 broad gates remain open; the
development flow is not yet a completed Q19 milestone.

**Non-gameplay checkpoint (historical).** The [acceptance queue](docs/non-gameplay-completion.md)
tracks the task to finish all non-gameplay checklist requirements. Work is
paused at the user's request for a GitHub checkpoint and break; remaining
requirements are still open.
The [checkpoint validation](docs/non-gameplay-completion.md#github-checkpoint-validation)
records a successful full Windows Release build, two corrected credits-test
expectations and 25 unresolved gameplay-related failures from the full suite.
Always copy the original functors and retain reference provenance. Gameplay
requirements remain deferred; mixed checklist items must not be checked off
until their full requirements are met. The queue records the copied screen-size
functor branches and passing Windows x64 settings-data regression.

**Help Movelist.** The previously unavailable Help action now opens the authored
character index and command pages without loading a match. All 19 lists passed
Windows x64 navigation checks, with controller open/back checks and inspected
renders. See the [menu inventory and evidence](docs/non-gameplay-completion.md#main-menu-action-inventory).
Full M07 presentation/platform acceptance and the other unavailable actions remain open.

**Credits and Contributors.** The original catalog, templates, page rotation,
animation callbacks, pause/acceleration and font-fitting paths are now connected
to Extras and story credits. Both installed catalogs contain 422 pages total.
The expanded comparison matches 1,148 original-code cases, including token
fallback/escapes, bounded UTF-8 decoding and one-based animation start ranges.
See the [text and timing correction](docs/non-gameplay-completion.md#credits-text-and-frame-conventions)
and [runtime integration](docs/non-gameplay-completion.md#credits-runtime-integration).
Full Otter scheduling, original device remapping, notification/audio presentation
and independent platform timing checks remain open; M07/M10 are not complete.

**Help Controls (live; full acceptance open).** Preview 12 includes the authored
23-row editor, input consumers and profile persistence; all 165 Windows tests
passed. The [current receipt](docs/checkpoints/preview12.json) supersedes the
old unavailable-screen status below. In-game entry, device styles and hardware
checks remain open. The following helper counts retain their original scope.
Traced `ACT_BUTTONCONFIG` through the original menu
dispatcher and options handler to the two-player desktop configuration. Copied
the keyboard/gamepad capture eligibility, selection and duplicate-rejection
functors; 36,597 cases match execution of the pinned original, including capture
history mutations before assignment. Keyboard/gamepad assignment and keyboard
defaults match 10,205 original executions, including ordered settings reads and
writes. The pad-defaults orchestration and native table resets also match 3,280
original executions, including cross-player keyboard conflicts and apply-call
order. Table/settings publication and reload now match 1,514 original executions,
including the complete reset call chain and missing-setting carryover. Optional
binding skips match 117,216 original executions, covering direction aliases,
pad priority and mapped keyboard slots while preserving device flags. Native
keyboard/pad table mutation now matches 17,096 original executions, including
ownership checks, partial swaps and mapper-specific input selection. The combined
capture-to-assignment path matches 4,704 full original-function executions,
including history retention after mapping failure and keyboard-slot indirection.
The outer sequence's distinct key selector and release predicate match 64,594
original executions. Active single-bind/Config All advancement and completion
match 10,336 original-handler cases from initialized prompts, including the
distinct single-bind keyboard rescan and publication on completion. Capture
prompt entry matches 2,432 original-handler cases, including row-keyword
selection, history clearing, exact title requests and both layout variants.
Binding captions/glyphs and the 16-row label refresh match 6,159 original
executions, including Unicode localization inputs and original formatting quirks.
Glyph-style override selection and its complete label-refresh call chain match
11,905 original executions, including all ASCII casing variants, unsigned device
bounds, untrimmed fallback and per-row settings reads. Physical device detection
and settings-service conversion remain separate acceptance work.
Original choice lookup and the pane's selection-refresh pass match 6,984 native
executions, preserving the exact player-suffix keyword list, PAD suffix order,
settings-store flag, duplicate-choice priority and unchanged indices on failure.
Glyph Set/Right Stick Assist changes now match 3,216 original callback executions,
including invalid/unchanged requests, ordered scene/audio requests, string writes
and dirty flags. Shortcut remap callbacks and actual playback remain open.
Explicit-code keyboard/pad remapping helpers match 18,104 original executions,
including all non-direction pad collisions, partial keyboard swaps on ownership
rejection, original availability checks and distinct return sentinels.
The combined binding-choice callback now matches 5,704 original executions:
classification/action conversion, remapping, ordered publication and calls to
settings application/row refresh. An initial store-routing mismatch was corrected;
table publication always uses game+2afc. Actual service effects remain open.
Shortcut combination parsing/serialization match 4,144 native cases, preserving
the original permissive token boundaries, exact lowercase names, deduplication
and sorted button order. The selected-shortcut edit branch also copies
FUN_00684a50 and its FUN_004560c0 publication behavior: first-press replacement,
continued accumulation, clear requests, defaults, animation and dirty/wait flags.
All 6,912 native comparisons match, including pad replacement and keyboard
append behavior. Navigation/commit flow remains open.
Menu activation, scene presentation and simultaneous-pane acceptance remain open. Native-slot
adapters, persistence, remaining capture behavior and screen integration remain
open before enabling the action.
See the [Controls reference trace](docs/non-gameplay-completion.md#controls-reference-trace).

**15 December roster checks.** See [Character parity](CHARACTER_PARITY.md)
for measured coverage, [deferred matchups](DEFERRED_MATCHUPS.md) for
opponent eligibility and [roster comparisons](docs/roster-comparison.md)
for reproduction steps. Filia has the first bounded pass. Keep the
full-system acceptance criteria in the completion checklist separate.

**First pass (E02–E07).** Use mirrors, isolated character checks and opponents
whose passes are complete. Keep other matchups on the backlog until both
characters are ready. The [Filia replay harness](docs/filia-comparison.md)
matched all 572 neutral starts and 50 prepared recovery starts over 99,792
ticks of the pinned original. The [team checks](docs/filia-inventory.md)
also cover 32 commands, six reserve supers, 54 named actions, 12 reserve
throw contacts and 48 first strike contacts. Check incoming assists,
contact during team switches, simultaneous attacks and complete match
sequences before accepting the character as a whole.

**Black Dahlia’s follow-up commands (E04–E07).** Check detonation,
friendly fire and Bell Ring after a tag. Compare resource use, damage
and the full child timelines with the original. Confirm a second summon
after the brigade exits in a complete match.

- [x] **Bunny Brigade exit in focused tests.** All three assistants
  were removed seven updates before reporting their exits. The last
  reported count now reaches zero. The summon flag cleared with and
  without a return tag, including when the player used Bell Ring.

- [x] **Black Dahlia’s barrel in 4b281911.** Fixed how the game
  stores and checks a 32-bit move identifier. All 16 launch attempts
  passed with both player orders and facings. The same representation
  is used by Umbrella’s Hunger manager and a Marie throw helper.
- [x] **Return tags in 4b281911.** Fixed 43 lost restrictions in
  104 exploratory sequences. The repeatable test covers 160 returns
  across nine fighters, with 140 active and 20 cleared restrictions.
  In a separate 176 attempts Umbrella could cast a new Bobblin’ Bubble
  after its burst, including when she had tagged out and back in.

- [x] **Jumping priority in dcd7922c.** All 1,680 choices agreed
  with the original. Marie’s jumping jab freezes for three ticks. Tested
  medium punch against heavy kick on Peacock, Cerebella and Umbrella,
  and against motions on the other 15 fighters.
- [x] **Test speed.** The 28 previous movement traces agreed byte for
  byte with line endings normalized when skipping pixel decoding in
  simulation-only tests. Full movement and rendering tests still load
  artwork. The dcd7922c Windows run took 426 seconds. The previous run took
  1,140 seconds under a different concurrent workload.

- [x] **Grounded priority in dcd7922c.** Matched 1,728 command
  selections across 18 fighters in both directions on hit and block.
  Includes press and release inputs and both orderings of medium punch
  and a motion. Check other cancel types separately.

- [x] **Countervenom and Diamond Deflector in dcd7922c.**
  Ordinary projectiles caused a failed counter to run the damage
  record twice. The two-bar deduction and both teams' meter changes
  now agree with the original across 88 attempts. Of 88 reflection
  attempts, 64 returned a single diamond. All 64 struck the active
  fighter. Also checked 64 neutral controls.

- [x] **Wall response in d2b64b66.** Corrected the hit flag for
  Filia's supers and used the shared turn and impact logic for Robo-Fortune.
  Compared 2,084 updates in 48 Gregor launches. All matched the original
  routines with measured positions and camera limits. Of 48 local Fenrir
  attempts, 32 reached 15 hits. The 1,000-frame replay converged with
  23 and 16 rollbacks. Check assist impacts and more launch angles.

- [x] **Projectiles after a team switch in 1dcd5e98.** Verified
  the original owner pointer and flag operations against 136 handoffs
  with both player orders and facings. This covers 84 dropped shadows,
  28 George projectiles and 24 set tears. All snapshots replayed. Check
  persistent companions, reflects and other character resources separately.
- [x] **Parasoul’s ignition rules in 1dcd5e98.** Matched
  10,564 samples on 152 tears. The old strength-based shortcut changed
  the outcome of 60 of the 140 trials. All cases replayed.
- [x] **Gregor trades in 5a8b7973.** Matched 144 incoming
  responses for 72 simultaneous strikes, one normal for each of 18
  fighters in both player orders and directions. A hit that ends the
  super no longer loses the super’s outgoing descriptor. Replayed each
  impact and the next 120 ticks and verified both fighters recovered.
  This covers a selected timing per opponent.
- [x] **Armor in 5a8b7973.** Ran the original override rules for
  14 Painwheel and 22 Big Band moves. Matched 288 contacts, including
  12 armor breaks. Replayed 24 sequences. Checked the return strike,
  a blocked charge, a sweep through Hatred Guard and Brass Knuckles.
  Check reserve armor and tag changes separately.
- [x] **Marie’s crouching LK and interruptions in 5a8b7973.**
  Corrected the height check on raised floors. Compared 10,052 updates
  in 48 sequences with two floor heights, both sides and both facings.
  Twelve relaunched the bunny. Twelve interrupted the summon, four of
  them before it appeared. The remaining trials included attempts to
  summon a second bunny while one was still active.
- [x] **Direct hit reactions in 7a9d3b99.** Matched 2,704 responses
  on 676 records across all 18 fighters. Saved both outgoing attacks
  before a trade. Fixed Beowulf's default gravity read. All 648 trade
  scenarios and 490 displacement checks passed on rerun.
- [x] **Big Band in 7a9d3b99.** Compared 44 five-bar attempts,
  including four rejections. Matched 13,460 updates and 40 releases.
  Check guard, team interruption and the remaining parry windows.
- [x] **Marie in 7a9d3b99.** Across 96 Dust Bunny throws, 88
  connected and eight missed. Matched 22,758 updates. Fixed direction
  after overshooting and the six-tick delay in summon availability.
- [x] **Recovery and Fenrir in 7a9d3b99.** The previous build passed
  105 of 107 Windows tests. Launch recovery waited for a neutral fall.
  Fighters now regain control in directional falls too. Turning during
  hitstun keeps world velocity, and launchers can travel above the view.
  All 18 launch checks and Filia’s capture and release passed on rerun.
- [x] **Umbrella against moving targets in 7a9d3b99.** The original
  agreed on 1,440 trials at four Hunger levels. Of these, 800 connected,
  576 were guarded and 64 missed jumping opponents.

- [x] **Double’s Moai in 7a9d3b99.** Matched 3,450 owner samples.
  The first 56 shots exposed 12 spawn differences. All 56 matched in
  the corrected test build, including the three aircraft heights.
- [x] **Attacker response in 7a9d3b99.** The original agreed on
  700 velocity and hitstop cases across 17 fighters. 394 changed the
  attacker’s values. Check moving guards separately.
- [x] **Nightmare Legion in 7a9d3b99.** With the direct reaction
  fixes 200 of 360 trials reached the last hit. There were 72 blocks
  and 88 misses.
  Against Parasoul the original routines agreed on 3,640 samples,
  including 870 teleport samples.
- [x] **Point hit reactions in 7a9d3b99.** The original routines
  agreed on 490 position and recoil checks across 49 hit records. Routed
  airborne hits through the landing record that halves recoil. This
  fixed 20 grounded sequences that dropped on Double’s seventh form.
- [x] **Valentine.** The original routines agreed on
  576 revival trials. Tested a point KO, assist KO, restore and tag-in.
  The counter dummy now recognizes an assist strike. Check other incoming
  projectiles and special exclusions separately.
- [x] **Circular inputs.** Matched 4,096 consecutive direction samples
  and 16,632 command checks for Cerebella, Fukua, Beowulf and Umbrella.
- [x] **Fukua’s five-bar throw.** Verified the catch, release, two-stage
  landing event and recovery. The local reference run matched 5,448
  airborne samples across all 72 defender, side and facing combinations.
- [x] **Menu and intro graphics.** Move the main menu and match-start
  layers to the direct GPU path. Verify 16 frames and the CPU fallback.
  Check live frame pacing and Linux separately.
- [x] **Character and stage select.** The portable Windows release
  passed 14 new comparison frames with no CPU overlay or GPU readback.
  Cursor movement measured 1.16 ms median and 4.77 ms at the 95th
  percentile in the offscreen run. Check live pacing separately.
- [x] **Parasoul.** Exercise tapped, held and released kicks with all
  three strengths on the ground and in the air in both directions. Check
  the launch, arc, landing, recovery and mirrored punch-shot clashes.
- [x] **Egret Charge.** Replace the host stage-edge trigger with the
  original rider and victim checks. Test midstage and both corners.
- [x] **Launch and carry cameras.** Matched 48,240 camera frames and
  7,362 carried steps. The original checked 4,986 release opportunities
  and agreed on 216 slams in the full suite.
- [x] **Peacock (Patricia).** Exercise each projectile family in both
  directions, including the taunt item, Goodfellas bomb, teleport explosion,
  Lenny, owner interruption and item rollback. Continue cross-character
  clashes, air guard and reflection checks under E04–E06.
- [x] **Grounded projectile reactions.** All 44 hit and block cases
  matched the original for facing, recoil, hitstop, stun and damage or
  chip. Item drops now retain the projectile and saved owner directions
  separately, including the Yukkuri Fortune variant.
- [x] **Meter.** Matched both teams' gains in those 44 contacts and
  3,780 isolated checks against the 18 defenders' reaction scripts.
- [x] **Counted hits.** Matched 6,500 counter and scale changes, 10,824
  damage calculations and the reconstructed beam totals at the observed
  31, 45 and 61 hits. Replayed all 108 beam inputs from the charge.
- [x] **Projectile clashes.** The original accepted or rejected the same
  1,624 ordered contacts and gave the same impact coordinates. Replaying
  the 36 setups reproduced 26 clashes and 10 passes.
- [x] **Shots against assists.** Replayed 432 LP+MK assist calls with
  three incoming shots. The original routines agreed on the unblocked
  damage and stun for all 250 observed reserve hits.
- [x] **Strikes against assists.** Replayed 576 LP and MP scenarios with
  all 18 attackers. Matched reserve life on 326 observed strike contacts.
- [x] **Filia projectiles.** Matched the original reactions in 576 Ringlet
  cases. Checked spin, repeat hits, Tricobezoar's marker and reflection.
- [x] **Counter damage and trade replay.** Replayed 648 standing attack
  setups across the roster. Checked Training overrides, one-life floors,
  lethal trades and the life lost in all 416 reflection cases.
- [x] **Filia versus assists.** Matched 256 hits and 176 protected
  overlaps using both shots, all 18 reserves and both directions.
- [x] **Filia projectile clashes.** Replayed 168 setups in both directions.
  Compared 1,683 pairs at the observed positions in both orders.
- [x] **Life settlement.** Matched both life layers across 90 low-life
  and full-life contacts. Rechecked reserve hits, reflected shots and
  Sekhmet's armor through the original rounding step.
- [x] **Attacks from an assist.** Replayed 432 setups with all 18
  reserves. Compared 210 contacts against the original routines.
- [x] **Cancelling after trades.** Replayed both players' medium punch
  inputs at seven delays in 756 jab scenarios. The interrupted fighter
  can no longer carry a stale hit flag into recovery.
- [x] **Big Band parries.** Compared chip, recoverable life, both meter
  awards, both pauses, displacement and velocity over 124 contacts.
  Replayed all cases and checked four Ringlet pauses separately.
- [x] **Projectile interception.** Compared 748 shot and helper pairs.
  Confirmed 266 contacts and 166 protected owners. Replayed 18 pending
  Egret responses to Filia's shots in both directions.
- [x] **Air guard.** Matched 4,536 inputs in each of three jump states
  and 160 airborne contact reactions, including automatic blocking.
- [x] **Follow-up blocks.** Matched 3,024 timer snapshots and 54,432
  subsequent guard decisions. Checked all six main Argus blocks on
  release in both directions.
- [x] **Pushblock.** Matched 6,048 frames in 216 trials. Replayed
  recovery, follow-up chip and meter, and a disappearing assist shot.
- [x] **Corner recoil.** Matched 12,240 frozen and active samples in
  720 trials. Checked 144 input sequences with a defender at the wall.
- [x] **Protection.** Matched 196,608 class and projectile checks and
  tested protected and exposed records in 18 mirrored shot scenarios.
- [x] **Diamond Deflector.** Tested 416 directional input sequences and
  checked all seven small drops separately. Matched 192 response link
  decisions and 32 checks for repeated contact against the original.
- [x] **Umbrella.** Ran standing HK against all 18 defenders with
  fractional starting positions, near corners and against jumps.
  Replaying from the leap reproduced the tracked state for 136 catches
  and 44 misses. Catches dealt 1,200 once on landing.
- [x] **Wall bounces.** Filia's standing HK against all 18 characters
  produced 36 rebounds in the corners and 36 landings before the wall
  at midstage. The reaction events and recovered checksums replayed.
  Robo-Fortune retains her own heavy-hit playback.
- [x] **Standing LP into MP.** On hit and block the 17 shared adapters
  now retain a buffered press before contact. All 3,080 input decisions
  matched the original command matcher using the measured contact tick.
- [x] **Competing follow-ups.** All 4,736 single timings and 4,032
  pairs matched the original across the roster. The previous queue
  chose the wrong normal in 2,016 cases.
- [x] **Peacock's Lenny.** Matched 288 owner contacts and reactions.
  Checked the opponent's meter and damage credit, both health layers
  and the first step of all 64 pushblocks.
- [x] **Bobblin' Bubble and Bubble Jump.** Matched 88 rectangle samples,
  reproduced 72 pops, replayed all 72 saves and tested 12 jump routes.
- [x] **Wish Maker.** Ran 216 sequences across the full roster. Verified
  72 blocks, 72 natural releases and 72 follow-up punches. All 144
  captures replayed with matching final checksums.
- [x] **Charge timing.** Matched 40,824 input decisions over 21 moves
  and replayed 504 complete inputs. Fixed Parasoul's missing slot and
  the last held tick of the charge window.
- [x] **Team supers.** Compared 11,448 reserve commands and 1,512
  position and velocity samples. Replayed one route into each fighter
  in both directions and player slots, a three-member chain, a dead
  reserve, a reduced meter threshold and a live Tricobezoar handoff.
- [x] **Ordinary jump landings.** Matched 7,560 attack decisions on
  the first five grounded ticks. Replayed 432 held-button inputs and
  eight Robo-Fortune throws on the ground and in the air.
- [x] **Air normals at the floor.** Compared 1,296 trajectories covering
  all 108 jumping normals against the original. Replayed 3,888 attempts
  to guard on the first three ticks of landing recovery.
- [x] **World height at contact.** The stage loader uses BottomClearance.
  Matched 38,896 floor cases. Cerebella's signed contact tests and
  Double's landing and recovery tests passed in the rebuilt executable.
- [x] **Final s.HK contact.** Compared 356 crossing attempts with the
  original command and collision routines. The last active frame gave
  188 captures. Both 96-tick whiff paths agreed on motion and pose.
- [x] **Napalm Toss and spawn offsets.** Matched 2,664 owner frames,
  1,740 child samples and 192 scaled launch positions in both facings.
- [x] **Projectile motion through first contact.** Matched 2,502 samples
  over 56 paths for Peacock and Parasoul. Compared 864 George launches
  after Bang on hit, block and recovery across all defenders.
- [x] **Repeat inputs.** Compared 5,314 sequences over eight fighters
  with the original clock and command scans. Corrected 100 missed inputs
  and 634 transitions delayed by a tick.

The [rendering and combat notes](docs/projectiles-and-menu-2026-12-14.md)
separate local regressions from comparisons with the original.

## Test inventory

The 14 December baseline after the intro fix had 71 Windows tests.
The Preview 8 source passed all 121 registered tests, a net increase
of 50. The 12 comparisons against the original used 48 fresh traces.
They include 46 traces captured during this test run. The [completion checklist](COMPLETION_CHECKLIST.md)
has 44 rows across five sections. Of those, 36 are partial and three
are implemented but unverified. The five bounded rows have additional
acceptance work too. A row may require multiple new tests.

## Fighter progress

All 18 Windows character suites passed in the 4b281911 build. Each
fighter also passed 224 competing button sequences, 636 reserve super
commands and 72 airborne attack trajectories against the original routines.
These checks cover both directions. Full match acceptance remains open
for all 18. The [character checklist](COMPLETION_CHECKLIST.md#characters)
has the remaining requirements.

The counts below show additional command trials in the
[charge](docs/projectiles-and-menu-2026-12-14.md#charge-timing) and
[repeat](docs/projectiles-and-menu-2026-12-14.md#buffered-follow-ups)
comparisons. A dash means that sweep did not include that fighter.
Counts measure tested inputs, including rejected inputs. They do not
measure how much of a character is finished.

| Fighter | Charge | Repeat | Next check |
| --- | ---: | ---: | --- |
| Filia | — | — | Compare incoming assist trajectories and contact during team switches |
| Cerebella | 5,832 | — | Test Showstopper against assists and corner jumps |
| Peacock | — | 2,544 | Verify Lenny and Argus contacts on assist exit |
| Parasoul | 17,496 | 208 | Check reflected projectiles against set tears |
| Ms. Fortune | — | — | Compare detached head contacts with assists |
| Painwheel | — | 624 | Compare flight cancels and assist armor |
| Valentine | — | 306 | Test multi-hit projectiles and late counter attempts |
| Squigly | — | — | Verify stance charge and release timing |
| Fukua | — | — | Check the five-bar throw in corners and shadow health refunds |
| Double | — | — | Check Moai projectile trades and team transitions |
| Big Band | 11,664 | — | Check parry windows and team interruption during the five-bar move |
| Eliza | — | 306 | Compare blood creation and Vampire resource use |
| Beowulf | — | — | Verify regrabs and the pin sequence |
| Robo-Fortune | — | — | Compare headrone spending and beam interactions |
| Annie | — | 102 | Verify Star Power during team switches |
| Umbrella | 5,832 | 1,122 | Check bubble reflections and releases during a team switch |
| Marie | — | 102 | Check Mortuary Charge and projectile reflection |
| Black Dahlia | — | — | Verify secondary projectiles, counters and ammunition |
| **Total** | **40,824** | **5,314** | |

## Combat first

1. [ ] **Movement and collision (E02, E05).** Verify the full movement
   and separation sequence with camera updates, captures and assists.
   Check s.HK during team changes and after a reflected bubble.
2. [ ] **Attack order and projectiles (E04–E06).** Check same-tick strikes,
   asymmetric projectile trades, clashes, delayed contacts, reflection,
   assists, multi-hit cooldowns and owner interruption. Verify each side's
   damage, hitstop, meter and cancel eligibility on the same frame.
3. [ ] **Cancels and input (E05, E07).** Measure first and last valid
   frames on hit, block and whiff. Cover button release, charges, buffered
   inputs, jumps, super chains and team switches. Trace Gregor into Fenrir
   and the remaining reserve characters.
4. [ ] **Hit reactions and defense (E03, E06).** Compare wall impacts,
   knockdowns, recovery, techs, armor, parries, pushblock, burst and
   invulnerability. Check combo limits, scaling, chip, fractional resources
   and lethal settlement.
5. [ ] **Roster and teams (E04–E08).** Work through every row of the
   [character matrix](COMPLETION_CHECKLIST.md#characters). Exercise actual
   commands and AI, both facings, assist entry and exit, throws, callbacks,
   character resources and the team sizes supported by the game.
6. [ ] **Determinism (N01, N03).** Repeat the new cases after a save,
   restore and rollback. Compare the first divergent tick and state.

## Remaining systems

- [ ] **Training and Versus (M01–M02).** Finish settings, recording,
  reversal conditions, overlays, results, double KOs and rematches.
- [ ] **Single player and AI (E08, M03–M06).** Play through Story,
  Arcade, Survival, challenges, tutorials and trials. Verify wins, losses,
  retries, objectives, boss behavior, credits and saved progress.
- [ ] **Presentation (M10).** Check attachment order and lifetime on the
  rest of the roster, camera easing, stage joints, HUD resources, effects,
  cut-ins, result screens and audio event timing. Revisit Boardwalk scenery.
- [ ] **Menus and saves (M07–M09).** Inventory inaccessible actions,
  complete help, replays and extras, and check localization, settings,
  records, unlocks and error recovery using isolated save fixtures.
- [ ] **Data, networking and platforms (E01, N01–N04, P01–P04).** Test
  archive variants, rollback convergence, local network faults, reconnects,
  builds and packages. Record separately any hardware, real network and
  cross-platform checks that have not run.

## Verification log

| Date | Scope | Evidence |
| --- | --- | --- |
| 14 Dec 2026 | Windows x64, 4b281911 | Preview 8 source passed all 121 tests and 12 original comparisons on 48 fresh traces. Includes [return tags](docs/projectiles-and-menu-2026-12-14.md#move-restrictions-after-a-return-tag), the [barrel launch](docs/projectiles-and-menu-2026-12-14.md#barrel-launch-and-move-identifiers) and the corrected digit test. |
| 14 Dec 2026 | Windows x64, 1ed60f7d | Passed 120 of 121 tests and all 12 comparison groups. The digit extractor rejected an unused argument. The fix keeps word comparisons separate from numerical operations. The first rerun stopped at 63 passes. |
| 14 Dec 2026 | Windows x64, dcd7922c | All 118 tests and all 12 original comparisons passed on 45 fresh traces. Covers [projectile counters](docs/projectiles-and-menu-2026-12-14.md#countervenom-and-reflected-shots-across-team-switches), [grounded](docs/projectiles-and-menu-2026-12-14.md#grounded-cancel-priority) and [airborne cancels](docs/projectiles-and-menu-2026-12-14.md#airborne-cancel-priority). |
| 14 Dec 2026 | Windows x64, d2b64b66 | All 115 tests and all 12 original comparisons passed on 42 fresh traces. Matched 48 [Gregor wall launches](docs/projectiles-and-menu-2026-12-14.md#gregor-and-the-wall-rebound). The Fenrir follow-up delays are local observations. |
| 14 Dec 2026 | Windows x64, 1dcd5e98 | All 114 tests and all 12 original comparisons passed on 41 fresh traces. Includes 140 [tear ignition](docs/projectiles-and-menu-2026-12-14.md#set-tear-ignition) sequences and 136 [team handoffs](docs/projectiles-and-menu-2026-12-14.md#projectiles-after-tags-and-assists). |
| 14 Dec 2026 | Windows x64, 5a8b7973 | All 112 tests and all 12 original comparisons passed on 39 fresh traces. [Armor](docs/projectiles-and-menu-2026-12-14.md#armor-and-return-damage), Marie’s crouching LK, interruptions and 72 [super trades](docs/projectiles-and-menu-2026-12-14.md#gregor-trades) are included. |
| 14 Dec 2026 | Windows x64, 7a9d3b99 | All 110 tests passed and all 12 original comparison groups passed on 36 fresh traces. Includes [Dahlia, Beowulf](docs/projectiles-and-menu-2026-12-14.md#direct-hit-reactions-and-trades), Big Band’s five-bar move and the first 96 Dust Bunny throws. Later armor and kick checks use a separate build. |
| 14 Dec 2026 | Windows x64, 0744f4f4 | 107 of 108 tests passed. Dahlia's MP trade failed. 11 of 12 groups passed with 34 traces. The movement comparison flagged ten Beowulf cases. Both [focused reruns](docs/projectiles-and-menu-2026-12-14.md#direct-hit-reactions-and-trades) passed after fixes. |
| 14 Dec 2026 | Windows x64 with Valentine and reserve changes | [105 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#valentines-revival-and-counter). All 12 original comparison groups passed with 31 fresh traces. |
| 14 Dec 2026 | Windows x64 with circular inputs and Fukua | [104 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#fukuas-five-bar-throw). The initial comparison passed 11 of 12 groups from 30 traces. Replaying movement with an isolated camera fixture passed. |
| 14 Dec 2026 | Windows x64 with repeat inputs and both selection cursors | [102 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#buffered-follow-ups). All 12 original comparison groups passed with 28 fresh traces. |
| 14 Dec 2026 | Windows x64 after GPU character select and camera edges | [101 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#character-and-stage-select). All 12 comparison groups passed with 27 fresh traces. |
| 14 Dec 2026 | Windows x64 initial camera comparison | [101 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#tracking-launches-and-egret-charge). 11 of 12 comparison groups passed. Corrected the 2,246 edge differences and reran movement successfully. |
| 14 Dec 2026 | Windows x64 character select | [30 rendering checks passed](docs/projectiles-and-menu-2026-12-14.md#character-and-stage-select) including seven new sequences. Verified the portable executable hash and data lookup. |
| 14 Dec 2026 | Windows x64 after George and reaction fixes | [100 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#projectile-motion-and-defender-state). All 12 comparison groups passed with 26 fresh traces. |
| 14 Dec 2026 | Windows x64 after stage height and tear changes | 98 of 99 tests and 11 of 12 comparisons passed. The clash check expected a contact one tick early. Reran the projectile comparison at the corrected tick. |
| 14 Dec 2026 | Windows x64 after air attack landings | [95 of 97 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#air-attacks-at-the-floor). Cerebella and Double failed. All 12 comparison groups passed with 23 fresh traces. |
| 14 Dec 2026 | Windows x64 after ordinary jump landings | [96 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#landing-inputs). All 12 comparison groups passed with 22 fresh traces. |
| 14 Dec 2026 | Windows x64 after team supers | [95 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#team-supers). All 12 comparison groups passed with 21 fresh traces. |
| 14 Dec 2026 | Windows x64 after charge timing | [94 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#charge-timing). All 12 comparison groups passed with 20 fresh traces. |
| 14 Dec 2026 | Windows x64 after bubbles | [93 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#wish-maker). All 12 comparison groups passed with 19 fresh traces. |
| 14 Dec 2026 | Windows x64 after Lenny | [91 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#lenny-and-his-own-team). After correcting the guard harness all 12 comparison groups passed with 17 fresh traces. |
| 14 Dec 2026 | Windows x64 after cancel priority | [90 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#competing-follow-ups). All 12 comparison groups passed with 16 fresh traces. |
| 14 Dec 2026 | Windows x64 after corner recoil | [89 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#corner-recoil). All 12 comparison groups passed with 15 fresh traces. |
| 14 Dec 2026 | Windows x64 after pushblock | [88 Release checks passed](docs/projectiles-and-menu-2026-12-14.md#pushblock) across the initial run and a corrected Cerebella test. The 12 original comparisons passed with 14 fresh traces. |
| 14 Dec 2026 | Windows x64 after follow-up blocks | [87 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#follow-up-blocks). All 12 comparison groups passed with 13 fresh traces. |
| 14 Dec 2026 | Windows x64 after air guard | [86 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#air-guard). All 12 comparison groups passed with 12 fresh traces. |
| 14 Dec 2026 | Windows x64 after Egret Dive and Umbrella helper checks | [84 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#projectile-interception). All 12 comparisons passed using ten fresh traces. |
| 14 Dec 2026 | Windows x64 after parry responses | [83 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#big-band-parries). All 12 comparison groups passed using nine fresh traces. |
| 14 Dec 2026 | Windows x64 after reserve attacks and trade cancels | [82 Release tests and all 12 comparison groups passed](docs/projectiles-and-menu-2026-12-14.md#repeating-the-comparisons). |
| 14 Dec 2026 | Windows x64 after life settlement | [81 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#counter-hits-and-trades). The original and host agreed on the 90 point contacts, 832 hits on assists and 416 deflection outcomes after rounding. |
| 14 Dec 2026 | Windows x64 after Filia projectile clashes | [81 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#filia-projectile-clashes). A later check revealed that the original floors both life layers after script execution. |
| 14 Dec 2026 | Windows x64 after counter hits and Filia assist contacts | [81 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#counter-hits-and-trades). The initial Versus run exposed a reversed one-life setting. Both lethal jab trades passed after correcting it. |
| 14 Dec 2026 | Windows x64 after Filia projectile reactions | [79 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#filia-projectile-reactions). Both copies of the runtime matched the tested binary. |
| 14 Dec 2026 | Windows x64 after point strikes against assists | [78 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#point-strikes-against-assists). The 576 scenarios include 26 with multiple hits against the reserve. |
| 14 Dec 2026 | Windows x64 after reserve projectile damage | [77 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#projectiles-against-assists). The new roster test includes six contacts that struck both fighters on the same tick. |
| 14 Dec 2026 | Windows x64 after combo scaling | [76 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#combo-damage). Added a roster beam test, per-hit Argus assertions and rollback checks for damage, meter and recovery. |
| 14 Dec 2026 | Windows x64 after deflection and targeting | [75 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#reaction-codes-and-beam-targets). Corrected reaction codes and Super Laser's target test. Replays of 108 beam scenarios revealed a separate damage scaling discrepancy. |
| 14 Dec 2026 | Windows x64 after contact protection | [75 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#contact-protection). The two Bang variants and heavy Quake now observe different protection masks. |
| 14 Dec 2026 | Windows x64 after projectile clashes | [75 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#projectile-clashes). All 36 shot setups replayed with the same contact results. |
| 14 Dec 2026 | Windows x64 after meter correction | [75 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#meter-on-hit-and-block). The roster meter test covers the one-stock threshold, five-stock cap and two reduced scaling values. |
| 14 Dec 2026 | Windows x64 after projectile facing correction | [74 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#grounded-projectile-reactions). Item direction now comes from the source and its saved owner. |
| 14 Dec 2026 | Windows x64 after the input buffer fix | [74 Release tests passed](docs/projectiles-and-menu-2026-12-14.md). [108 super sequences](docs/projectiles-and-menu-2026-12-14.md#gregor-into-fenrir) identified two close edge decisions. The original agreed on all 312 sampled pairs. |
| 14 Dec 2026 | Windows x64 after wall bounces | [72 Release tests passed](docs/projectiles-and-menu-2026-12-14.md#wall-bounces). The [body comparison](docs/projectiles-and-menu-2026-12-14.md#point-fighter-separation) matched 5,184 pairs and the motion test matched another 8,640. |
| 14 Dec 2026 | Windows x64 after combat and rendering changes | [72 Release tests passed](docs/projectiles-and-menu-2026-12-14.md). Battle Opera now uses the gameplay view during the super portrait. |
| 14 Dec 2026 | Projectile boundaries | [48,864 x86 comparisons](docs/projectiles-and-menu-2026-12-14.md#projectile-boundaries) matched across 1,018 child definitions on the 18-fighter roster. |
| 14 Dec 2026 | Windows x64 baseline after the intro fix | [71 Release tests passed](docs/combat-runtime-2026-12-14.md). All three Umbrella entrances checked from both sides. |
| 14 Dec 2026 | Local comparisons against the installed executable | [44,010 box transforms and 352,080 edge decisions](docs/combat-runtime-2026-12-14.md#comparing-collision-against-the-installed-executable) and [137,518 other cases](docs/encounter-comparison.md) agreed. Match timing and interactions remain open. |

For each change, record the reproduction, what the original establishes,
the regression check and any unresolved differences. Keep the last tested
build identifiable. A blocked comparison stays open while independent
work continues.
