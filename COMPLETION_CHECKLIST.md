# Rough Cut completion checklist

The [work queue](RECOMP_TASKS.md) tracks the active investigation, next
tasks and verified results.

**Preview 12 · 29 December 2026**

The repository's
[first-page checklist](README.md#completion-checklist) summarizes this document.
This is a feature/evidence audit, not a percentage derived from recovered
function counts. Historical notes under `docs/` retain their original dates;
older statements about deferred multiplayer or neutral AI are superseded by
[multiplayer](docs/multiplayer.md) and [original AI](docs/original-ai.md).

## What done means

- [ ] Every supported original mode completes without placeholder continuation.
- [ ] All 18 fighters and supported teams meet the combat comparison matrix.
- [ ] CPU opponents receive equivalent engine state and behave correctly across difficulties.
- [ ] Menus, presentation, settings, local saves and progression meet their acceptance criteria.
- [ ] Steam-free online play is reliable and deterministic across Windows/Linux.
- [ ] Both packaged platforms pass release checks, with outstanding blockers resolved.

Behavioral compatibility is the target; copying every internal function or
memory layout is unnecessary. Steam accounts, friends/invites, transport and
matchmaking services, achievements, cloud saves, Steam Input-specific setup and
retail-client interoperability are excluded. Controller input itself is included.
No original assets are redistributed.

## Status definitions

| Status | Meaning |
| --- | --- |
| Verified, bounded | A named behavior has reference-backed checks within an explicit scope. It does not certify the whole subsystem. |
| Implemented, unverified | Code and an accessible flow exist; full original-game equivalence or platform coverage has not been demonstrated. |
| Partial | A working subset exists with known missing behavior or remaining parity work. |
| Missing | The original user-facing flow is not implemented in this preview. |

Only a completed, specifically worded milestone gets a checked box. A test's
existence is not proof it passed in the current release. Asset-free CI cannot
validate full fights against original assets.

The [first quick-win batch](docs/completion-quick-wins.md) closes eight bounded
Controls, persistence, Help, data-layout and delivery milestones. It verifies
seven existing-behavior items and repairs two host input paths within the eighth.
The post-Preview-12 repair passed seven focused Windows tests and four additional
depot test executions. These checks do not close any whole subsystem below.

- [x] **Help Controller Remap (development, Q09)** — The authored screen handles
  two keyboard banks and five physical pad slots, including confirm/cancel and
  shared menu/gameplay routing. [Reference and acceptance](docs/controller-remap.md):
  5,148 native cases with zero mismatches, eight focused Windows tests and four
  depot executions. Hardware, Linux and other original entry contexts remain open.

- [x] **Offline pause Controls (development, Q10)** — Shared owner-aware entry,
  binding capture/save, untouched-pane closure and seven-frame exit are checked.
  [Reference and acceptance](docs/controls-contexts.md): 7,920 native cases with
  zero mismatches, thirteen focused Windows tests and eight depot executions.
  See Q11/Q12 below for the follow-on Help/settings work; other entry contexts
  and broad acceptance remain open.

- [x] **Original in-game How to Play (development, Q11)** — Authored artwork,
  localization, release gate, combined accept/cancel and five-frame return.
- [x] **Paused Settings (development, Q12)** — Original eight-row page, scoped
  defaults, persistence and return without changing the enclosing encounter.
  The [shared reference and acceptance](docs/ingame-help-settings.md) records
  13,290 matching native cases, 169/169 Windows CTests and eight depot executions.
  Full original presentation, hardware, Linux and the broad gates remain open.

- [x] **Local two-player Controller Choice (development, Q13)** — Both Local
  Versus and Tournament require both assignments before entering character
  select; cancel and simultaneous accept/cancel preserve the original order.
- [x] **Tournament setup and rules (development, Q14)** — Forced two-player
  button check, fixed round/clock overrides, twenty-frame configured Start
  hold, reselection and the original Controller Choice return loop are checked.
  The [shared reference and acceptance](docs/tournament-mode.md) records
  19,360 matching native cases, sixteen separate native return traces,
  170/170 Windows CTests and four additional depot executions. Full original
  select/pause timing, hold-progress artwork, hardware and Linux remain open.

- [x] **Completion records (development, Q15)** — Marked Story, Arcade and
  Survival victories persist to host-owned storage, preserve unknown records
  and retry failed saves. [Reference and acceptance](docs/gallery-progression.md):
  172/172 Windows CTests, six depot executions and 17,920 matching native
  comparisons across the writer and Gallery parsing foundation. Gallery's
  screen and viewed-state writer are added by Q17 below; Q16 adds the full-unlock consumer.

- [x] **Marie 300% route and isolated Gallery movies (development, Q16)** — The
  original Extras TOC reaches intro, boss fight, loss/retry, ending and credits;
  its full-unlock records persist. All 181 Gallery movies traverse independently.
  [Reference and acceptance](docs/gallery-routes.md): nine focused CTests, four
  depot executions and 18,496 matching native comparisons. Two existing host
  repairs and one local original-script patch are counted separately. Gallery's
  browser/viewer are added by Q17 below; notification artwork remains open.

- [x] **Official Art Gallery (development, Q17)** — Browse all 36 categories,
  view 930 full-size images, play isolated movies, choose among 49 BGM entries,
  and retain viewed progress and movie-return selection.
  [Reference and acceptance](docs/gallery-ui.md): 175/175 Windows CTests, six
  depot executions and 22,538 matching native comparisons. One new flow and
  four components are separate from existing verification and two intentional
  original-behavior corrections. Full presentation timing remains open.

- [x] **Replay file/control foundation (development, Q18)** — Four recovered
  components and paired-file storage pass one focused CTest and 9,273 matching
  native comparisons. [Reference and scope](docs/replay-foundation.md).
  Live recording/playback now have [development evidence](docs/replay-foundation.md).
  [Replay Theater integration](docs/replay-ui.md) now adds a reachable flow.
  Its wider acceptance remains unfinished; Q18 does not close M07.

## Engine and combat

| ID | Status | Current evidence | Completion requirement |
| --- | --- | --- | --- |
| E01 | Verified, bounded | [Archive reader](src/gfs.cpp), [FOIT reader](src/foit.cpp), [asset resolution](src/sprite_asset.cpp) load local original data. | Preserve validated bounds/format behavior and exercise both supported depot layouts; reject corrupt data safely. |
| E02 | Verified, bounded | [Movement audit](docs/character-movement.md) and [landing checks](docs/jump-landings.md). | Verify collision-clipped movement, state changes, facing, stage edges and all character exceptions in full matches. |
| E03 | Verified, bounded | [Damage arithmetic](docs/damage-scaling.md), [capture](docs/beowulf-function-parity.md), [capture tests](tests/foit_capture_test.cpp). | Finish per-record ordering/proration, lethal settlement, fractional transfers and all team/difficulty factors. |
| E04 | Partial | [Script evaluator](src/foit_script.cpp), [playback](src/cerebella.hpp), [contact state](src/foit_script.hpp). [Script flags](docs/script-flags.md) include captured and last-contact word writes. The Windows comparison runner matched 39,008 dispatcher cases. Missing optional operands remain explicit. | Inventory and resolve required engine operands, callbacks, related entities and scheduling behavior for every supported move. |
| E05 | Partial | [Combat/input host](src/main_menu.cpp), [live test suite](tests/). | Compare normals, specials, supers, cancel windows, buffering/negative edges, collision and hit/block outcomes in both facings and air/ground states. |
| E06 | Partial | Throws, captures, guard, pushblock, tech and burst paths exist. | Original-reference coverage for defense, IPS/undizzy, armor, invulnerability, recovery, corner and simultaneous-contact edge cases. |
| E07 | Partial | Local Versus supports teams, assists, tags, [team supers](docs/projectiles-and-menu-2026-12-14.md#team-supers), rounds, KO/timeouts and rematches. See [mode notes](docs/project.md#local-versus-match-flow-2026-11-27). | Exhaustive solo/team ratios, DHC/alpha counters, incoming, double KO, draw/tiebreaker and resource behavior. |
| E08 | Verified, bounded | [AI acceptance](docs/ai-completion-handoff.md): 216/216 full host fights across all 18 fighters, six difficulties and both orientations; 224 original API cases; 30 local script-patch families; rollback checks. | Full-match retail comparisons, remaining unconsumed entity fields, and wider decision coverage remain separate. Boss/debug/tutorial scripting is not certified by this CPU matrix. |


- [x] **Local Versus results menu** — Select rematch, character select, direct stage change or main menu. The [Windows tests](docs/encounter-comparison.md#local-versus) cover keyboard and controller input, canceling a stage change, and retaining palettes.
- [ ] **Hit recovery and wall bounce** — Match the retail stun update order and route ordinary wall-bounce hits through the authored impact, rebound and fall. [Retail function and move-record comparison](docs/character-follow-up.md#hit-recovery-and-wall-bounce-comparison).

## Characters

Current destination status: **1,630 active verified + 14 original-inactive +
0 unresolved = 1,644 residual destinations accounted for**. The corrected
gameplay checkpoint passed **164/164 tests** and **216/216 bot matches**.
The final Controls integration build separately passed **165/165 tests**
([current evidence](docs/remake-completion.md)). Its source/binary pin remains
separate from the earlier bot matrix and frozen-combat comparison receipts. The [current character audit](docs/character-completion-audit.md)
reconciles these results with the six wider acceptance workstreams. The
older per-character notes below retain historical scopes; do not count them
as current missing implementations without checking the later evidence.

The [per-character verification queue](CHARACTER_PARITY.md) tracks the
bounded first pass and outstanding cases. Full character acceptance below
also requires the remaining engine, presentation and team checks.

The [17-agent character pass](docs/roster-character-agents.md) records the
December 26 fixes and their original comparisons. Its
[W57 checkpoint](docs/roster-w57-checkpoint.md) retains the separate combat,
focused regression and broader acceptance results.

- [x] **Windows x64 live collision and team regression audit** — All 18 character suites and seven shared checks passed. Verified selected live hits, whiffs, captures, tags, assists, reserve entry and rollback. [Coverage and open cases](docs/character-follow-up.md#live-collision-and-team-audit).
- [x] **Simultaneous grounded jab trade** — Both Filias take damage on the same tick in both orientations. Lethal trades eliminate both fighters.
- [x] **Counter damage and trade replay** — [648 standing attack sequences](docs/projectiles-and-menu-2026-12-14.md#counter-hits-and-trades) cover all 18 mirror matches in both directions. Check full match timing separately.
- [x] **Mirrored light Napalm Shot clash** — In the 1,000-unit fixture both shots set tears on contact. The [clash comparison](docs/projectiles-and-menu-2026-12-14.md#projectile-clashes) matched 1,624 ordered tests, including passes above or below other projectiles.
- [x] **Meter on hit and block** — [3,780 samples](docs/projectiles-and-menu-2026-12-14.md#meter-on-hit-and-block) matched the original record calculations for both teams across the 18 defenders.
- [x] **Umbrella s.HK contact** — [Standing heavy kick](docs/projectiles-and-menu-2026-12-14.md#umbrella) produced 136 catches and 44 misses in 180 scenarios against all 18 defenders. Replaying from the leap reproduced the tracked state in each case.
- [x] **Point fighter separation** — The [native comparison](docs/projectiles-and-menu-2026-12-14.md#point-fighter-separation) matched 5,184 pairs of body corrections. A separate 8,640 horizontal motion samples compared the final X and signed correction. Captures, assist weighting and full stage interactions remain open.
- [x] **Standing LP into MP** — [3,080 input decisions](docs/projectiles-and-menu-2026-12-14.md#light-punch-into-medium-punch) agreed with the original matcher using each fighter's link and the contact tick observed in Training.
- [x] **Projectile edge flags** — [48,864 paired decisions](docs/projectiles-and-menu-2026-12-14.md#projectile-boundaries) matched the original for 1,018 child definitions. The same test compares all 512 combinations of the contact flags and relative team.
- [x] **Grounded projectile reactions** — [44 contacts](docs/projectiles-and-menu-2026-12-14.md#grounded-projectile-reactions) matched the original for facing, horizontal impulse, victim hitstop, stun and damage or chip.
- [x] **Contact protection** — The [class and projectile checks](docs/projectiles-and-menu-2026-12-14.md#contact-protection) agreed for 196,608 combinations of the two bytes and three projectile states.
- [x] **Diamond Deflector** — [416 input trials](docs/projectiles-and-menu-2026-12-14.md#diamond-deflector) cover Bang, two George variants, seven small items and three Napalm Shot strengths.
- [x] **Filia to Robo-Fortune DHC regression** — The [Gregor follow-up](docs/combat-runtime-2026-12-14.md#cancel-conditions) switches to Robo-Fortune and spends the second bar. The retail cancel window still needs measurement.
- [x] **Reserve super commands** — The [roster comparison](docs/projectiles-and-menu-2026-12-14.md#team-supers) covers 11,448 inputs, 72 live handoffs and 1,512 position and velocity samples.
- [x] **Input after a jump** — The [landing comparison](docs/projectiles-and-menu-2026-12-14.md#landing-inputs) covers 7,560 decisions across the roster, with 432 held inputs and eight additional throw replays.
- [x] **Air attacks on descent** — The [floor comparison](docs/projectiles-and-menu-2026-12-14.md#air-attacks-at-the-floor) covers 108 jumping normals across 1,296 approaches and 38,896 stage contact cases.
- [x] **Landing-frame capture** — The [s.HK comparison](docs/projectiles-and-menu-2026-12-14.md#landing-frame-capture) checked 356 standing setups across 18 opponents. The original selected the same catch or miss on each attempt.
- [x] **Kick tears** — [Launch and flight](docs/projectiles-and-menu-2026-12-14.md#napalm-toss-flight) agreed for 72 throws with integer and fractional positions.
- [x] **Circular inputs** — [Four fighters](docs/projectiles-and-menu-2026-12-14.md#circular-inputs) matched 4,096 direction samples and 16,632 standing commands.
- [x] **Fukua’s five-bar grab** — [72 successful trials](docs/projectiles-and-menu-2026-12-14.md#fukuas-five-bar-throw) cover the timed capture, controlled drop, release, flight and landing hit against all 18 fighters. Corner behavior remains open.
- [ ] **Full roster acceptance** — Verify remaining move and team combinations, including other DHC routes, asymmetric projectile trades and matched retail recordings of the crossover routes.


See the [fighter progress table](RECOMP_TASKS.md#fighter-progress) for
the latest verified command counts and the next check for each fighter.
All 18 playable adapters are present. **None is marked fully retail-equivalent.**
Each row also requires E02–E08, move-by-move reference checks, team interactions,
both facings, input paths, resource boundaries and deterministic replay. The
specific remaining work below comes from source TODOs and existing audits;
absence of a named TODO is not evidence that a character is finished.

| Character | Status | Evidence / known remaining work |
| --- | --- | --- |
| Filia | Partial | [622 first-pass combat comparisons](docs/filia-comparison.md) covering 99,792 ticks, including movement, defense, throws, cancels and supers. [Gregor trades](docs/projectiles-and-menu-2026-12-14.md#gregor-trades) matched 144 incoming responses. [Gregor’s last hit and wall response](docs/projectiles-and-menu-2026-12-14.md#gregor-and-the-wall-rebound) matched 48 launches against Robo-Fortune. [Team checks](docs/filia-inventory.md) cover selection, outgoing tags, 54 named assist cases, 12 reserve throw contacts and 48 assist strikes in mirrors. Full match timing, incoming assist travel and interruptions remain open. |
| Cerebella | Partial | [Hitboxes](docs/cerebella-hitboxes.md), [visibility](docs/visibility-and-hud-border.md), [Diamond Deflector](docs/projectiles-and-menu-2026-12-14.md#diamond-deflector), [adapter](src/cerebella.hpp). Full callbacks and team/defensive parity remain. |
| Peacock | Partial | [Combat checks](tests/peacock_moves_test.cpp) cover the projectile families, charged items, Argus and Lenny. Further clash, reflection, assist and team checks remain. |
| Parasoul | Partial | [Combat checks](tests/parasoul_moves_test.cpp) cover the six kick tosses, shot clashes and Egret Charge edges. [Charge timing](docs/projectiles-and-menu-2026-12-14.md#charge-timing) covers 9 moves. [Set tear ignition](docs/projectiles-and-menu-2026-12-14.md#set-tear-ignition) matched 140 focused trials. Verify reflection, supers and teams. |
| Ms. Fortune | Partial | [Head audit](docs/msfortune-audit-2026-12-03.md). Not every original head collision/callback or full-match behavior is recovered. |
| Painwheel | Partial | [Adapter](src/painwheel.hpp), [combat checks](tests/painwheel_moves_test.cpp). [Hatred Guard](docs/projectiles-and-menu-2026-12-14.md#armor-and-return-damage) matched the tested armor and return strikes. Check flight cancels, multi-target attacks and teams. |
| Valentine | Partial | [Adapter](src/valentine.hpp), [combat checks](tests/valentine_moves_test.cpp). [Revival and Countervenom](docs/projectiles-and-menu-2026-12-14.md#valentines-revival-and-counter) cover both reserve slots and point and assist strikes. Check additional projectiles, unusual knockout poses and other callbacks. |
| Squigly | Partial | [Adapter](src/squigly.hpp), [combat checks](tests/squigly_moves_test.cpp). Full charge/stance, command, super and team parity remains. |
| Fukua | Partial | [Five-bar throw](docs/projectiles-and-menu-2026-12-14.md#fukuas-five-bar-throw), [adapter](src/fukua.hpp). Check corners, shadow health drain and refund, armor, invulnerability and team behavior. |
| Double | Partial | [Adapter](src/double.hpp), [Nightmare Legion and Moai](docs/projectiles-and-menu-2026-12-14.md#doubles-transformations) use their authored links. Verify delayed projectile clashes, team transitions and all remaining callbacks. |
| Big Band | Partial | [Adapter](src/bigband.hpp), [combat checks](tests/bigband_moves_test.cpp). [Manual and Training parries](docs/projectiles-and-menu-2026-12-14.md#big-band-parries) match the original response calculations on 124 contacts. The [five-bar move](docs/projectiles-and-menu-2026-12-14.md#big-bands-five-bar-move) matched 40 releases in focused tests. The [armor responses](docs/projectiles-and-menu-2026-12-14.md#armor-and-return-damage) matched 22 move records. Check full input windows, presentation and teams. |
| Eliza | Partial | [Adapter](src/eliza.hpp). [Ground blood collection and Vampire healing](docs/character-follow-up.md) have focused tests. Natural pool creation, complete Vampire mode, reserve and team callbacks still need comparison. |
| Beowulf | Partial | [Bounded native probes](docs/beowulf-function-parity.md), [reference route](docs/beowulf-reference.md). Pin/referee, complete EX/regrab, Hype HUD/announcer and exact reference route remain. The recorded combat and intro checks now pass locally; see [combat follow-up](docs/combat-failures-2026-12-13.md) and [presentation validation](docs/presentation.md). |
| Robo-Fortune | Partial | [Adapter](src/robofortune.hpp), [combat checks](tests/robofortune_moves_test.cpp). Complete headrone, beam, resource and team interaction parity remains. |
| Annie | Partial | [Adapter](src/annie.hpp), [combat checks](tests/annie_moves_test.cpp). Team/DHC callbacks and dedicated Star Power HUD verification remain. |
| Umbrella | Partial | [Training Hunger settings](docs/character-follow-up.md) drive the manager. The [moving catches](docs/projectiles-and-menu-2026-12-14.md#attacker-hitstop-and-moving-catches), [standing HK](docs/projectiles-and-menu-2026-12-14.md#umbrella) and [jumping HP](docs/combat-failures-2026-12-13.md) checks exercise hits and whiffs. [Bubble attacks, jumps and Wish Maker](docs/projectiles-and-menu-2026-12-14.md#bobblin-bubble-and-bubble-jump) cover selected routes. [Return tags](docs/projectiles-and-menu-2026-12-14.md#move-restrictions-after-a-return-tag) cover bubble recasts. Simultaneous bubbles, reflection and full Hunger HUD parity remain. |
| Marie | Partial | [Playable adapter](src/marie.hpp). [Dust Bunny](docs/projectiles-and-menu-2026-12-14.md#maries-dust-bunny) matched 96 tosses through removal and 48 follow-up scenarios in focused checks. Check Mortuary Charge, armor, reflection and team supers. |
| Black Dahlia | Partial | [Adapter](src/blackdahlia.hpp), [combat checks](tests/blackdahlia_moves_test.cpp). [Barrel launches](docs/projectiles-and-menu-2026-12-14.md#barrel-launch-and-move-identifiers) now use the original signal. Counter, empower, secondary projectile interactions, reserve ammunition, full active-ammunition presentation and team supers remain open. |

## Modes and user-facing systems

- [x] **M04/M05 route rules** — The Windows development build passed the nine-fight Arcade route and two full Survival loops with the fight 10 modifiers, Boss Marie at fight 18, health recovery and KO revival.
- [ ] **M04/M05 gameplay and release** — Resolve the Win32 allocation failure, verify Linux gameplay and compare full encounters, presentation and progression against the original.

On 13 December 2026, Windows Release tests on local base `d0d5d25` with pending script changes passed `arcade-run` and `bossmarie-data` on Win32 and x64. The x64 `arcade-moves` test also passed boss phases, KO, retry, credits and the Survival loop. The Win32 `arcade-moves` run reported `bad allocation` after both boss phase transitions. Route tests use controlled outcomes. Preview 7 uses x64 on Windows. The Win32 issue remains open.

| ID | Status | Current behavior | Completion requirement |
| --- | --- | --- | --- |
| M01 | Partial | Local Versus includes a four-option results menu with direct stage changes. | Complete original rules and all round and team edge cases in E07. |
| M02 | Partial | Training has dummy settings, recording/playback, CPU, command lists, state save/load and overlays. | Complete every supported setting, reversal/playback condition, display and original training behavior. |
| M03 | Partial | [All 129 Story fights](docs/encounter-comparison.md#story) start, including 19 BossMarie appearances and six other modified encounters. A loss or draw offers a retry. | Compare complete fights, boss behavior, team scaling, progression, encounter overrides and presentation timing. |
| M04 | Partial | Local Arcade loads eight random fights, original BossMarie and credits; retry retains the encounter. [Evidence and scope](docs/arcade-endless.md). | Complete retail match/presentation, random eligibility/order and progression/record parity, including Linux asset-backed verification. |
| M05 | Partial | [Survival](docs/arcade-endless.md) loops after BossMarie. The local build also includes CPU Quick Match, [all 26 challenges](docs/encounter-comparison.md#challenges) and the [original Marie 300% Extras route](docs/gallery-routes.md). | Verify full Survival and challenge playthroughs, rule boundaries, results and records. |
| M06 | Partial | [Preview 8 lesson runtime](docs/lessons-and-quick-match.md) loads 44 tutorials and 72 trials. Basic Attacks has a live completion and progress reload test. | Verify every objective and opponent, assist and move restrictions, presentation, resets, progression and Linux gameplay. |
| M07 | Partial | Title/main menu, selections, settings, Credits, all 19 Help command lists, the 23-row Controls editor, offline pause Controls, Help Controller Remap, [authored in-game Help/paused Settings](docs/ingame-help-settings.md), [bounded Tournament setup/rules with Local Controller Choice](docs/tournament-mode.md), [Official Art Gallery](docs/gallery-ui.md) and development [Replay Theater](docs/replay-ui.md) are reachable. None of the five initially inaccessible menu flows remain unavailable; full Replay Theater acceptance is open. | Finish replay online recording/compatibility, original select/pause presentation, remaining Controls/controller-choice entry contexts and full presentation/platform acceptance. |
| M08 | Partial | Settings, Controls profiles, lesson/challenge wins and [Story/Arcade completion records](docs/gallery-progression.md) use host-owned files. [Gallery unlocks and viewed progress](docs/gallery-ui.md), migration, transactional reload and failed saves have bounded checks. | Complete progression, unlocks, records, migration and failure handling. Original save compatibility remains unverified. |
| M09 | Partial | [Original settings](docs/original-settings.md), voices, video options and localization consumers exist. | Exercise every supported consumer, platform mode switch and translated layout against original behavior. |
| M10 | Partial | Original sprites/stages, HUD, portraits, effects, super cut-ins, music/voices and announcers render/play. [Active Hunger/ammunition displays and normal/Perfect round-end artwork](docs/presentation.md) are implemented. | Finish camera/effect/UI timing, specialized resources/HUDs, audio edge cases and text/font/presentation parity. |

- [x] **New Meridian Boardwalk spectators** — Background characters render at left, center and right camera positions on Windows hardware and software renderers. [Stage audit](docs/character-follow-up.md#new-meridian-boardwalk-spectators).
- [x] **Help Movelist navigation, Windows x64** — The Help action opens all 19 installed command lists without starting a fight. Keyboard navigation, controller open/back and return-to-Help checks passed; rendered pages were inspected. [Evidence and remaining presentation/platform scope](docs/non-gameplay-completion.md#movelist-validation).
- [x] **Credits and Contributors navigation, Windows x64 development build** — Both original catalogs use recovered layouts and scrolling callbacks. Pause/resume, held actions, controller priority, all 422 page preparations, menu return and story-route handoff passed on both installed data layouts. [Evidence and remaining timing/platform scope](docs/non-gameplay-completion.md#credits-runtime-integration).
- [ ] **New Meridian Boardwalk skeletal scenery** — Verify wheel and other joint-driven scenery placement and animation against retail.

## Steam-free online play

| ID | Status | Current evidence | Completion requirement |
| --- | --- | --- | --- |
| N01 | Verified, bounded | [Recovered packet functions](docs/original-netplay-protocol.md), packet vectors and GGPO rollback tests. | Preserve protocol checks while validating real match convergence for all supported simulation behavior. |
| N02 | Implemented, unverified | [Lobbies, quick match, chat, challenger queue, spectators and rematches](docs/multiplayer.md); real two-process/late-spectator fixtures. | Real-network soak testing, latency/loss stalls, disconnect/rejoin behavior and all teams/characters. The temporary TCP relay retains head-of-line blocking. |
| N03 | Partial | Build/data compatibility checks, synchronized seed/rules and confirmed-frame checksums exist. | Windows↔Linux determinism with identical original assets and broad full-match coverage. CI does not contain those assets. |
| N04 | Implemented, unverified | [Standalone Linux/Windows host releases](https://github.com/Anonnie04/skullgirls-rough-cut-host/releases). | Validate the intended public deployment/load profile and document operational limits. GitHub hosts downloads, not a running public game server. |

## Platforms and release acceptance

| ID | Status | Evidence | Completion requirement |
| --- | --- | --- | --- |
| P01 | Implemented, unverified | Windows Direct3D/SDL3 input and Linux OpenGL/SDL2 input, shared simulation. | Asset-backed controller, rendering, audio and performance checks on representative hardware for both platforms. |
| P02 | Verified, bounded | [Preview 12 platform jobs and public downloads](docs/checkpoints/preview12.json) passed; [Windows 11-to-12 upgrade](docs/completion-quick-wins.md) preserves data paths/user files and validates both local depots. | Complete graphical launch and upgrade/install acceptance across supported systems; retain runtimes/notices and current release checks. |
| P03 | Partial | Focused synthetic/native/reference and asset-backed suites exist. | Complete the comparison matrix; record exact revision, executable/data identity, commands, expected/actual results and known failures for each release. |
| P04 | Partial | Asset-independent CI and local asset-backed testing have different coverage. | Do not claim asset-backed, cross-platform or hardware parity from asset-free CI. Complete those independent gates before a full-parity release. |

## Local Windows x64 verification (14 December 2026)

The Preview 8 Windows x64 build passed all 121 registered Release tests
and all 12 comparison groups against the installed executable on 48
fresh traces. The silent data check also passed. The local executable
had SHA-256 `4b2819119ede2b975af441f5fd3aee21e6b533c3feafeec9ad5b9363c8f59f8c`.
The release files have separate checksums.

The new [return checks](docs/projectiles-and-menu-2026-12-14.md#move-restrictions-after-a-return-tag)
exercise 160 switches across nine fighters and 176 of Umbrella's bubble
commands. The [barrel tests](docs/projectiles-and-menu-2026-12-14.md#barrel-launch-and-move-identifiers)
cover 16 launches. A previous build passed 120 of 121 Windows tests.
Decimal extraction rejected an unused argument. Restoring the original
handling of that argument fixed the regression.

Build dcd7922c passed all 118 Windows Release tests and all 12 original
comparison groups on 45 fresh traces. The original agreed on 3,408
[command selections](docs/projectiles-and-menu-2026-12-14.md#grounded-cancel-priority)
and the tested [projectile defenses](docs/projectiles-and-menu-2026-12-14.md#countervenom-and-reflected-shots-across-team-switches).
The silent runtime data check passed.

Build d2b64b66 passed all 115 Windows Release tests and all 12 original
comparison groups on 42 fresh traces. The [wall response](docs/projectiles-and-menu-2026-12-14.md#gregor-and-the-wall-rebound)
agreed over 2,084 updates using measured positions and camera limits.
The silent runtime data check passed.

Build 1dcd5e98 passed all 114 Windows Release tests and all 12 original
comparison groups on 41 fresh traces. This includes 10,564 set tear
updates and 136 checks of [projectile ownership after team changes](docs/projectiles-and-menu-2026-12-14.md#projectiles-after-tags-and-assists).
The silent runtime data check passed.

Build 5a8b7973 passed all 112 Windows Release tests and 12 original
comparison groups on 39 fresh traces. This includes Marie’s kick and
interruptions, Painwheel and Big Band’s armor and 72 Gregor trades.

Build 7a9d3b99 passed all 110 Windows Release tests, including the
18 character suites and rollback. The 12 original comparison groups
passed with 36 fresh traces. The silent runtime data check passed.
[Verification notes](docs/projectiles-and-menu-2026-12-14.md) distinguish
the focused tests for later changes.

The 0744f4f4 build passed 107 of 108 Windows tests and 11 of 12
original comparisons on 34 traces. [Dahlia’s trade and Beowulf’s
launcher](docs/projectiles-and-menu-2026-12-14.md#direct-hit-reactions-and-trades)
passed focused reruns and the complete 7a9d3b99 suite.

All 104 registered Release tests passed after the
[menu, projectile and reaction changes](docs/projectiles-and-menu-2026-12-14.md).
The first comparison passed 11 of 12 groups using 30 fresh traces.
The camera fixture overwrote state for the throw tests. The full
movement group then passed on the same traces with an isolated camera.
[Projectile motion](docs/projectiles-and-menu-2026-12-14.md#projectile-motion-and-defender-state)
matched 2,502 flight samples and 864 George launches after Bang.
The [follow-up comparison](docs/projectiles-and-menu-2026-12-14.md#buffered-follow-ups)
matched 5,314 repeat inputs for eight fighters.
The [camera comparison](docs/projectiles-and-menu-2026-12-14.md#tracking-launches-and-egret-charge)
matched 48,240 frames, including 216 rider releases.
The [character selector](docs/projectiles-and-menu-2026-12-14.md#character-and-stage-select)
passed 14 offscreen comparisons on the new GPU path. Live input and
display timing remain open.
The Windows suite now checks the menu and intro renderer, 180 Umbrella
crossing scenarios, 3,080 standing punch input timings and 3,780 meter cases. The projectile
boundary comparison matched 48,864 pairs and all 512 contact flag cases.
It also matched 196,608 protection cases. The [deflection test](docs/projectiles-and-menu-2026-12-14.md#diamond-deflector)
covers 416 trials. The original and reconstructed conditions agreed on
192 branch decisions and 32 repeat-contact checks.
The [combo comparison](docs/projectiles-and-menu-2026-12-14.md#combo-damage)
matched 10,824 damage calculations and 6,500 reaction updates. The 108
beam replays use the observed hit counts as inputs to the original routines.
The [assist comparison](docs/projectiles-and-menu-2026-12-14.md#projectiles-against-assists)
matched damage and stun for 250 observed hits in 432 scenarios.
The [strike comparison](docs/projectiles-and-menu-2026-12-14.md#point-strikes-against-assists)
matched reserve life on 326 observed contacts in 576 scenarios.
The [Filia comparison](docs/projectiles-and-menu-2026-12-14.md#filia-projectile-reactions)
matched the original reaction checks for 576 Ringlet cases.
The [reserve comparison](docs/projectiles-and-menu-2026-12-14.md#filia-projectiles-against-assists)
matched 432 overlapping shots, including 176 protected contacts.
The [Filia clash test](docs/projectiles-and-menu-2026-12-14.md#filia-projectile-clashes)
matched 3,366 ordered decisions. The [life tests](docs/projectiles-and-menu-2026-12-14.md#counter-hits-and-trades)
check both health layers after rounding for 90 point contacts.
The [reserve attack checks](docs/projectiles-and-menu-2026-12-14.md#attacks-from-an-assist)
cover 432 scenarios and 210 comparisons with the original. The trade
test adds 756 jab cancel sequences. The [combined command](docs/projectiles-and-menu-2026-12-14.md#repeating-the-comparisons)
passed all 12 comparisons on the same build.
The [parry comparison](docs/projectiles-and-menu-2026-12-14.md#big-band-parries)
includes 16 airborne contacts and 36 repeated beam contacts.
The [helper checks](docs/projectiles-and-menu-2026-12-14.md#projectile-interception)
matched all 748 box pairs, including 266 intercepted shots.
The [air guard tests](docs/projectiles-and-menu-2026-12-14.md#air-guard)
matched 13,608 original jump guard decisions and 160 airborne contacts.
The [follow-up tests](docs/projectiles-and-menu-2026-12-14.md#follow-up-blocks)
matched 54,432 guard decisions during blockstun.
The [pushblock checks](docs/projectiles-and-menu-2026-12-14.md#pushblock)
matched 6,048 frames across 216 trials.
The [corner recoil checks](docs/projectiles-and-menu-2026-12-14.md#corner-recoil)
matched 12,240 samples and replayed 144 input sequences.
The [normal cancel checks](docs/projectiles-and-menu-2026-12-14.md#competing-follow-ups)
matched 4,736 additional input timings and 4,032 competing follow-ups.
The [Lenny checks](docs/projectiles-and-menu-2026-12-14.md#lenny-and-his-own-team)
matched 288 self-hit, guard and protection cases.
The [bubble checks](docs/projectiles-and-menu-2026-12-14.md#bobblin-bubble-and-bubble-jump)
cover 80 attacks, 12 jump routes and 216 Wish Maker inputs.
The [charge comparison](docs/projectiles-and-menu-2026-12-14.md#charge-timing)
matched 40,824 input decisions across 21 moves and four fighters.

The earlier 71-test run used the installed data on the development tree
based on `e56f8a1`. The [combat follow-up](docs/combat-runtime-2026-12-14.md)
checks both facings in Training and compares 44,010 box transforms and 352,080
edge decisions against the original code. The [encounter report](docs/encounter-comparison.md)
records the original executable and archive hashes, reproduction commands,
and the fixes for five failures in the first run. The eight shared combat
comparisons matched 137,518 cases. Story and challenge startup checks
matched timers, team meter and health for 155 encounters with shared
base life and ordinary offline settings.

The tests cover selected cases for all 18 fighters and local networking
with a late spectator and rematch. Complete playthroughs, remaining
character and team interactions, progression, real networks and Linux
gameplay remain open. The Windows build is a local development executable.

## Local combat follow-up (13 December 2026)

Both full Beowulf and Umbrella combat suites now pass locally. The Beowulf
landing cancellation was fixed; Umbrella's short-airtime j.HP fixture was
corrected and retained as an explicit whiff regression alongside a valid hit
case. [Evidence and validation scope](docs/combat-failures-2026-12-13.md).
The three checks that failed in Preview 6 now pass in focused local reruns;
this is not a new full-suite audit or full character parity certification.

## Local round-ending follow-up (13 December 2026)

[KO/time-out/draw/double-KO presentation](docs/round-end-presentation.md) now
uses original outcome keys, localized captions, font pages and label tracks,
with a continuous ending clock across knockout recovery and results.
Preview 7 includes this follow-up.
Full captured-match timing and platform acceptance remain open.

## Preview 7 presentation validation

The focused presentation target rebuilds the application, resource/HUD, intro,
match-start/result, Versus and rollback regressions. See [presentation evidence
and remaining acceptance requirements](docs/presentation.md) and [Preview 7
release notes](docs/releases/0.1.0-preview.7.md). Beowulf intro recovery now
passes. The later combat follow-up above resolves the two recorded combat
checks as well. No new whole-suite pass
count is inferred from that focused rerun.

## Previous full audit (Preview 6)

Before release preparation, the current Windows rebuild passed all five focused
checks: original AI API, all 18 original AI scripts (1,800 frames each), live CPU
combat/snapshot replay, regular story encounters and netplay combat regression.
This demonstrates those fixtures, not whole-game parity.

The release workflow builds the Windows installer and Linux AppImage from the
same tag, runs all available asset-independent checks on their respective native
runners, verifies both artifact checksums, then publishes both installers and
this checklist together. The checklist is also included inside both packages.

The complete rebuilt Windows x64 local suite ran **63 checks: 60 passed and 3
failed**, in 177.28 seconds. The failures recorded at that baseline were:

| Check | Observed failure |
| --- | --- |
| `beowulf-moves` | `Combat damages Parasoul: 124 facing=1` |
| `umbrella-moves` | `Umbrella combat damage move=171 facing=1` |
| `intro-moves` | `Returns to playable idle: beowulf` |

The Beowulf combat failure reproduces the one disclosed in Preview 4. The
Umbrella and intro failures are current findings; this audit does not establish
when they were introduced. At that baseline the two combat failures were release limitations. The local
follow-ups above now resolve all three recorded failing checks. This is
not a clean full-suite result or full character parity. The local run used
source `239819281c94bcadd39ba6088f5aa8ab53d03879` with packaging/docs-only
changes pending. See [the release notes](docs/releases/0.1.0-preview.6.md) for
the commands and platform distinction.

## Updating this checklist

- [ ] Pick a named unchecked requirement and its original reference behavior.
- [ ] Implement it and add meaningful comparisons/regressions for the affected scope.
- [ ] Run those checks on the actual revision/platform; record failures as well as passes.
- [ ] Update the relevant evidence/status and front-page milestone, then publish a matching preview.
- [ ] Mark the overall job complete only when the completion requirements above are met.

## Local Arcade and Endless follow-up (13 December 2026)

Preview 7 now exposes Arcade and Survival from Single Player. Survival
implements the requested Endless mode with the original 18-fight repeating
route and health carry-over. BossMarie uses her original separate character
and AI data. [Recovered functions, checks and remaining limits](docs/arcade-endless.md).
Preview 7 includes these modes. Linux gameplay with original assets remains unverified.
