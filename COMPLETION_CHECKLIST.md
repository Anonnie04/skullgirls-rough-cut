# Rough Cut completion checklist

Audit baseline: **13 December 2026 · 0.1.0-preview.7**. The repository's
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

## Engine and combat

| ID | Status | Current evidence | Completion requirement |
| --- | --- | --- | --- |
| E01 | Verified, bounded | [Archive reader](src/gfs.cpp), [FOIT reader](src/foit.cpp), [asset resolution](src/sprite_asset.cpp) load local original data. | Preserve validated bounds/format behavior and exercise both supported depot layouts; reject corrupt data safely. |
| E02 | Verified, bounded | [Movement audit](docs/character-movement.md) and [landing checks](docs/jump-landings.md). | Verify collision-clipped movement, state changes, facing, stage edges and all character exceptions in full matches. |
| E03 | Verified, bounded | [Damage arithmetic](docs/damage-scaling.md), [capture](docs/beowulf-function-parity.md), [capture tests](tests/foit_capture_test.cpp). | Finish per-record ordering/proration, lethal settlement, fractional transfers and all team/difficulty factors. |
| E04 | Partial | [Script evaluator](src/foit_script.cpp), [playback](src/cerebella.hpp), [contact state](src/foit_script.hpp). [Script flags](docs/script-flags.md) include captured and last-contact word writes. The Windows comparison runner matched 39,008 dispatcher cases. Missing optional operands remain explicit. | Inventory and resolve required engine operands, callbacks, related entities and scheduling behavior for every supported move. |
| E05 | Partial | [Combat/input host](src/main_menu.cpp), [live test suite](tests/). | Compare normals, specials, supers, cancel windows, buffering/negative edges, collision and hit/block outcomes in both facings and air/ground states. |
| E06 | Partial | Throws, captures, guard, pushblock, tech and burst paths exist. | Original-reference coverage for defense, IPS/undizzy, armor, invulnerability, recovery, corner and simultaneous-contact edge cases. |
| E07 | Partial | Local Versus supports teams, assists, tags, rounds, KO/timeouts and rematches; [mode notes](docs/project.md#local-versus-match-flow-2026-11-27). | Exhaustive solo/team ratios, DHC/alpha counters, incoming, double KO, draw/tiebreaker and resource behavior. |
| E08 | Partial | [Original AI runtime](docs/original-ai.md), [18-script tests](tests/original_ai_test.cpp), [live CPU test](tests/cpu_moves_test.cpp). | Compare full matches at all six ordinary difficulties; complete the original child/projectile graph and remaining consumed state. Boss/debug/tutorial scripting is not certified. |

## Characters

All 18 playable adapters are present. **None is marked fully retail-equivalent.**
Each row also requires E02–E08, move-by-move reference checks, team interactions,
both facings, input paths, resource boundaries and deterministic replay. The
specific remaining work below comes from source TODOs and existing audits;
absence of a named TODO is not evidence that a character is finished.

| Character | Status | Evidence / known remaining work |
| --- | --- | --- |
| Filia | Partial | [Reference combat](tests/reference_moves_test.cpp), [movement](docs/character-movement.md). Full move/team/edge-case comparison remains. |
| Cerebella | Partial | [Hitboxes](docs/cerebella-hitboxes.md), [visibility](docs/visibility-and-hud-border.md), [adapter](src/cerebella.hpp). Full callbacks and team/defensive parity remain. |
| Peacock | Partial | [Adapter](src/peacock.hpp), [combat checks](tests/peacock_moves_test.cpp). Exhaustive projectile, teleport, summon and team interactions remain. |
| Parasoul | Partial | [Adapter](src/parasoul.hpp), [combat checks](tests/parasoul_moves_test.cpp). Exhaustive tears/egrets, charge, supers and team interactions remain. |
| Ms. Fortune | Partial | [Head audit](docs/msfortune-audit-2026-12-03.md). Not every original head collision/callback or full-match behavior is recovered. |
| Painwheel | Partial | [Adapter](src/painwheel.hpp), [combat checks](tests/painwheel_moves_test.cpp). Flight, armor, cancels and team paths need full original comparison. |
| Valentine | Partial | [Adapter](src/valentine.hpp), [combat checks](tests/valentine_moves_test.cpp). s.AED revival and the counter dummy-clone hook remain; other callbacks still need exhaustive parity checks. |
| Squigly | Partial | [Adapter](src/squigly.hpp), [combat checks](tests/squigly_moves_test.cpp). Full charge/stance, command, super and team parity remains. |
| Fukua | Partial | [Five-bar throw host gate](src/main_menu.cpp), [adapter](src/fukua.hpp). Remaining opponent/landing/bomb callbacks and complete team parity. |
| Double | Partial | [Adapter](src/double.hpp), [Nightmare Legion host path](src/main_menu.cpp). Opponent-linked morph sequence and complete team parity. |
| Big Band | Partial | [Adapter](src/bigband.hpp), [combat checks](tests/bigband_moves_test.cpp). Parry interception and five-bar trumpet/song paths still require completion/verification. |
| Eliza | Partial | [Adapter](src/eliza.hpp). Blood-pool collection and Vampire owner-health/healing callbacks remain. |
| Beowulf | Partial | [Bounded native probes](docs/beowulf-function-parity.md), [reference route](docs/beowulf-reference.md). Pin/referee, complete EX/regrab, Hype HUD/announcer and exact reference route remain. The recorded combat and intro checks now pass locally; see [combat follow-up](docs/combat-failures-2026-12-13.md) and [presentation validation](docs/presentation.md). |
| Robo-Fortune | Partial | [Adapter](src/robofortune.hpp), [combat checks](tests/robofortune_moves_test.cpp). Complete headrone, beam, resource and team interaction parity remains. |
| Annie | Partial | [Adapter](src/annie.hpp), [combat checks](tests/annie_moves_test.cpp). Team/DHC callbacks and dedicated Star Power HUD verification remain. |
| Umbrella | Partial | [Adapter](src/umbrella.hpp). Bubble pop/capture/Jump, s.HK catch eligibility, reflection and full Hunger HUD parity remain; the active meter now renders its original artwork and state. The recorded j.HP hit-fixture failure is resolved with explicit hit/whiff checks; see [combat follow-up](docs/combat-failures-2026-12-13.md). |
| Marie | Partial | [Playable adapter](src/marie.hpp). Mortuary Charge/Dust Bunny callbacks, armor, summon interruption and team/DHC validation remain. This is not BossMarie. |
| Black Dahlia | Partial | [Adapter](src/blackdahlia.hpp), [combat checks](tests/blackdahlia_moves_test.cpp). Counter/empower and secondary projectile interactions, reserve ammunition indicators, full active-ammunition presentation parity and team/DHC parity remain. |

## Modes and user-facing systems

- [x] **M04/M05 route rules** — The Windows development build passed the nine-fight Arcade route and two full Survival loops with the fight 10 modifiers, Boss Marie at fight 18, health recovery and KO revival.
- [ ] **M04/M05 gameplay and release** — Resolve the Win32 allocation failure, verify Linux gameplay and compare full encounters, presentation and progression against the original.

On 13 December 2026, Windows Release tests on local base `d0d5d25` with pending script changes passed `arcade-run` and `bossmarie-data` on Win32 and x64. The x64 `arcade-moves` test also passed boss phases, KO, retry, credits and the Survival loop. The Win32 `arcade-moves` run reported `bad allocation` after both boss phase transitions. Route tests use controlled outcomes. Preview 7 uses x64 on Windows. The Win32 issue remains open.

| ID | Status | Current behavior | Completion requirement |
| --- | --- | --- | --- |
| M01 | Partial | Local Versus, team/palette/stage selection, pause, results and rematch work. | Complete original rules and all round/team edge cases; see E07. |
| M02 | Partial | Training has dummy settings, recording/playback, CPU, command lists, state save/load and overlays. | Complete every supported setting, reversal/playback condition, display and original training behavior. |
| M03 | Partial | All 18 story routes, endings/post-credits and regular encounters are available. | Authentic BossMarie, scripted health/meter/difficulty overrides and all preview checkpoints must become playable; complete text/presentation timing. |
| M04 | Partial | Local Arcade loads eight random fights, original BossMarie and credits; retry retains the encounter. [Evidence and scope](docs/arcade-endless.md). | Complete retail match/presentation, random eligibility/order and progression/record parity, including Linux asset-backed verification. |
| M05 | Partial | Local Survival supplies Endless: native health recovery/revival, enhanced fight 10, BossMarie at fight 18 and repeating routes. [Mode notes](docs/arcade-endless.md). [Post-Preview 7 development](docs/lessons-and-quick-match.md) adds CPU Quick Match, five challenges and the Marie 300% fight. | Verify complete Survival parity and implement the remaining distinct shipped flows, encounters and results. |
| M06 | Partial | [Post-Preview 7 lesson runtime](docs/lessons-and-quick-match.md) loads 44 tutorials and 72 trials. Basic Attacks has a live completion and progress reload test. | Verify every objective and opponent, assist and move restrictions, presentation, resets, progression and Linux gameplay. |
| M07 | Partial | Title/main menu, selections, settings, development-build Credits and some help/command flows exist; unavailable actions are reported. | Finish intended help/extras/gallery/replay navigation and inventory any remaining menu actions. |
| M08 | Partial | Settings persist in a separate Rough Cut configuration. The development build also tracks local lesson completion. | Deliberately define/implement local progression, unlocks and records; validate migration/failure handling. Original saves/unlocks are not currently claimed compatible. |
| M09 | Partial | [Original settings](docs/original-settings.md), voices, video options and localization consumers exist. | Exercise every supported consumer, platform mode switch and translated layout against original behavior. |
| M10 | Partial | Original sprites/stages, HUD, portraits, effects, super cut-ins, music/voices and announcers render/play. [Active Hunger/ammunition displays and normal/Perfect round-end artwork](docs/presentation.md) are implemented. | Finish camera/effect/UI timing, specialized resources/HUDs, audio edge cases and text/font/presentation parity. |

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
| P02 | Verified, bounded | [Windows Setup](scripts/package-windows.ps1), [Linux AppImage](scripts/package-linux.sh), launcher/data validation tests. | Both fresh build jobs pass, packages contain required runtimes/notices, and install/launch/upgrade/uninstall are exercised on supported systems. |
| P03 | Partial | Focused synthetic/native/reference and asset-backed suites exist. | Complete the comparison matrix; record exact revision, executable/data identity, commands, expected/actual results and known failures for each release. |
| P04 | Partial | Asset-independent CI and local asset-backed testing have different coverage. | Do not claim asset-backed, cross-platform or hardware parity from asset-free CI. Complete those independent gates before a full-parity release. |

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
