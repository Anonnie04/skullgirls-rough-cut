# Skullgirls: Rough Cut

Unofficial reconstruction of Skullgirls 2nd Encore. **Work in progress; full original-game parity is not complete.** Requires your own original game assets.

**Latest preview · [0.1.0-preview.14](https://github.com/Anonnie04/skullgirls-rough-cut/releases/tag/v0.1.0-preview.14)** · [Windows x64 installer](https://github.com/Anonnie04/skullgirls-rough-cut/releases/download/v0.1.0-preview.14/Skullgirls-Rough-Cut-0.1.0-preview.14-windows-x64-setup.exe) · [Linux AppImage](https://github.com/Anonnie04/skullgirls-rough-cut/releases/download/v0.1.0-preview.14/Skullgirls-Rough-Cut-0.1.0-preview.14-linux-x86_64.AppImage) · [Checksums](https://github.com/Anonnie04/skullgirls-rough-cut/releases/download/v0.1.0-preview.14/SHA256SUMS.txt)

**Testing on this development PC?** Use the desktop **Skullgirls - Play Latest**
shortcut or double-click **[PLAY.cmd](PLAY.cmd)**. [START HERE](START%20HERE.md)
identifies the staged build and maps the project folders. Developer and historical
executables under `build/` are separate from this human-testing entry point.

## Changes in Preview 14

- Both Training menus now expose all 34 settings. The lesson catalog uses
  localized names for all 72 trials.
- Background characters move and react to hits. New Meridian's road
  reflections cover the full street.
- Umbrella's Hunger cue plays once during a sustained state. Other fixes
  cover Bite Grab, Peacock's barrage and Beowulf's chairless grabs.
- The Arcade continue screen offers Try Again and Give Up. Controller
  assignment, Gallery navigation and replay version warnings have also
  changed. Use matching builds and game files for online play.

The [Windows development build](docs/polish-20.md) passed 185 tests with game
data. Keyboard runs saved progress in [39 tutorials and 18 trials](docs/lesson-coverage.md).
The [preceding build](docs/polish-19.md) completed all 18 Story routes and
[26 Challenges](docs/challenge-coverage.md). The [release notes](docs/releases/0.1.0-preview.14.md),
[publication receipt](docs/checkpoints/preview14.json) and
[checklist](COMPLETION_CHECKLIST.md#current-verification-pass) describe
the remaining work, including rapid block voices and platform testing.

## Changes in Preview 13

- Fixed Black Dahlia's stalled tea-party outro, chair/body ordering and bomb
  sonar lingering on the result screen. [Original references and checks](docs/dahlia-user-report-2026-12-29.md).
- Added [Official Art Gallery](docs/gallery-ui.md), the [Marie 300% Extras route](docs/gallery-routes.md),
  [Tournament setup](docs/tournament-mode.md), and [completion records](docs/gallery-progression.md).
- Added [Controller Remap](docs/controller-remap.md), [offline pause Controls](docs/controls-contexts.md),
  and [authored How to Play / paused Settings](docs/ingame-help-settings.md).
- [Replay Theater](docs/replay-ui.md) records versus rounds and offers playback,
  rewind and either-player takeover. The online recorder replaces predicted
  frames after rollback and saves confirmed rounds, with bounded checks for
  spectators and failed-save retry.
- Added a stable desktop/development launch entry so human testing uses the
  verified application in `runtime/`.

Preview 13 added development implementations of all five previously
inaccessible menu flows. Preview 14 addresses the Arcade continue screen
and Peacock contact ordering. See the [Preview 13 notes](docs/releases/0.1.0-preview.13.md),
[publication receipt](docs/checkpoints/preview13.json), and [completion ledger](docs/remake-completion.md).

## Changes in Preview 12

- Integrated original-backed regular tags and completed the residual destination audit: 1,630 active destinations verified, 14 inactive in the supplied original, and zero unresolved destinations in that inventory.
- Completed the bot engine interface and local script repairs, then corrected capture freezes, reaction timing, deferred helper movement and projectile hitstop across the roster.
- Help & Options → Controls now opens the authored two-player editor, with Config All, individual bindings, shortcuts, Restore Defaults and saved profiles consumed by gameplay and menus.
- The corrected gameplay checkpoint passed 216 bot matches and 164 tests. Its 20,166 combat replays and 1,208 shared regressions have zero unexplained differences after separately recorded original-fixture corrections. The final Controls integration build separately passes all 165 tests.

At its release, Preview 12 left Controller Remap, Official Art Gallery, Replay Theater and Tournament Mode unavailable. Preview 13 includes their development implementations; broader gameplay/platform acceptance remains open. See the [Preview 12 release notes](docs/releases/0.1.0-preview.12.md) and [completion ledger](docs/remake-completion.md).

## Changes in Preview 11

- Corrected Painwheel's Scythe captures and Flight controls, and Valentine's status persistence during hit reactions.
- Preserved measured member resources across switches, exposed saved resources and living children to the original CPU scripts, and added the original reserve-ammunition HUD selection.
- Fixed Fortune recall timing, Eliza's anchor return, Big Band's sliding-loop rounding and Marie Bunny animation randomness. Includes the current recovered controls and credits work.
- Completed the [bounded C64 character first pass](docs/roster-first-pass64.md): all 17 remaining full default suites pass on the shared Windows build, with 20,166 matching combat replays and 1,208 passing shared regressions.

The separate candidate24 tag rewrite is not included. Full move-route, live-team and presentation parity remain in the [wider queue](docs/roster-full-acceptance.md). See the [Preview 11 release notes](docs/releases/0.1.0-preview.11.md) for changes, verification scope and remaining work.

## Changes in Preview 10

- Play online with TLS on Windows and Linux. Update both players and spectators to Preview 10, and use [Host 0.1.3](https://github.com/Anonnie04/skullgirls-rough-cut-host/releases/tag/v0.1.3) for Internet play. See [multiplayer setup](docs/multiplayer.md).
- Lobby messages explain failed joins. A waiting challenger can take a disconnected player's seat and start a fresh match.
- Combat updates cover projectiles, assists, throws, recovery timing and character intros. The [character ledger](CHARACTER_PARITY.md) records matching results for all 20,166 combat replays in the surveyed set. Work continues on additional matchups and team mechanics.

## Completion checklist

The goal is the original game's supported observable behavior on Windows and Linux, **excluding Steam integration**. A working feature or passing regression test does not, by itself, establish retail parity. Checked items below are specific delivered milestones; unchecked items are the remaining completion requirements.

### Delivered milestones

- [x] **Development Q17: Official Art Gallery** — Browse 36 categories, view 930 images, choose BGM and return from isolated movies with viewed progress retained. [Checks and remaining presentation work](docs/gallery-ui.md); included in Preview 13.

- [x] Help Controls opens the authored 23-row editor; Config All, shortcuts, saved profiles, migration and Restore Defaults have bounded Windows checks. The [quick-win ledger](docs/completion-quick-wins.md) separates post-Preview-12 input repairs and remaining Controls acceptance.
- [x] The public Preview 11 → 12 Windows upgrade preserves local settings, Controls and lesson files, remembers original-data paths, and retains user files on uninstall. [Package checks and scope](docs/completion-quick-wins.md#upgrade-reproduction).
- [x] Credits and Contributors use recovered functors, layouts and font atlases, with Windows menu/story return checks on both installed data layouts. Included in Preview 11; [verification scope and remaining timing/platform work](docs/non-gameplay-completion.md#credits-runtime-integration) remain explicit.

- [x] Load the user's GFS/FOIT, sprite, palette, stage and audio assets without distributing game content.
- [x] Native Windows and Linux preview applications, Windows Setup and a Linux AppImage.
- [x] Original active-character Hunger/ammunition displays and normal/Perfect round-end artwork; [presentation evidence and remaining work](docs/presentation.md).
- [x] Original KO/time-out/draw/double-KO captions and ending fonts in seven languages; [implementation and verification](docs/round-end-presentation.md).
- [x] Playable adapters for all 18 roster characters, character/palette/stage selection and local Versus.
- [x] Training room with dummy controls, recording/playback, settings and combat save/load.
- [x] Execute all 18 original character Lua AI scripts in Story and Training; preserve suspended bot state in snapshots.
- [x] Local Arcade through Boss Marie and credits, plus looping Endless/Survival with original health recovery; [implementation and verification scope](docs/arcade-endless.md).
- [x] Preview all 18 original story routes, endings and post-credits scenes; regular encounters use original character AI.
- [x] Steam-free relay multiplayer: lobby browsing, quick match, chat, queues, spectators, results and rematches.
- [x] Recovered GGPO synchronization and packet functions, with bounded rollback/convergence tests.
- [x] [Original-code checks for movement, collision and damage](docs/combat-runtime-2026-12-14.md) and mirrored Training replays across all 18 playable fighters.
- [x] [Filia first-pass harness](docs/filia-comparison.md) with 622 combat cases and separate checks for team commands, named assists, reserve throws, reserve supers and intros.

### Preview 7 verification (13 December 2026)

- [x] **Arcade and Survival route rules (M04/M05)** — Verified the nine-fight Arcade route, two 18-fight Survival loops, health recovery and teammate revival in the Windows development build. [Test results and remaining work](COMPLETION_CHECKLIST.md#modes-and-user-facing-systems).

- [x] [Script flag handling](docs/script-flags.md) for captured fighters and last contacts passed 39,008 dispatcher comparisons, including 96 word-write cases.

The Windows x64 gameplay test passed. The separate Win32 build failed during Arcade testing and is excluded from Preview 7.

### Changes in Preview 8

- [x] Moved the main menu, intro and character and stage selection to the GPU. See the [rendering checks and timings](docs/projectiles-and-menu-2026-12-14.md#main-menu-and-match-start).
- [x] Corrected Umbrella’s [entrance layers](docs/combat-runtime-2026-12-14.md#umbrella-entrances), Parasoul’s [tear trajectories](docs/projectiles-and-menu-2026-12-14.md#napalm-toss-flight) and [Egret Charge](docs/projectiles-and-menu-2026-12-14.md#tracking-launches-and-egret-charge), and [Peacock’s projectiles](docs/projectiles-and-menu-2026-12-14.md#peacock).
- [x] Fixed [cancel priority](docs/projectiles-and-menu-2026-12-14.md#grounded-cancel-priority), [move restrictions after tags](docs/projectiles-and-menu-2026-12-14.md#move-restrictions-after-a-return-tag) and [Black Dahlia’s barrel launch](docs/projectiles-and-menu-2026-12-14.md#barrel-launch-and-move-identifiers).

- [x] Loaded objective lists for all 44 installed tutorials and 72 trials. Completed Basic Attacks with live inputs and verified that its saved progress reopens on Windows x64.
- [x] Started all 129 Story fights across the 18 routes with their installed teams, stages and opponents. This includes Boss Marie on both sides and the scripted health and meter encounters.
- [x] Opened all 26 challenges and tested their opponent scripts, timeout outcomes and selected restrictions on Windows x64.
- [x] Added Play Again, Change Characters, Change Stage and Return to Main Menu to local Versus results.

See the [encounter and results audit](docs/encounter-comparison.md) and [lesson notes](docs/lessons-and-quick-match.md) for tested scenarios and outstanding work.

### Required before calling the recomp complete

- [ ] **Combat — partial:** verify every character's moves, cancels, collisions, throws, damage, meter and defensive systems against the original.
- [ ] **Character callbacks — partial:** finish the known specialized move/resource/projectile callbacks listed in the [character checklist](COMPLETION_CHECKLIST.md#characters).
- [ ] **Team combat — partial:** finish and compare assist/tag/DHC/revival, incoming, KO and timeout edge cases for all team sizes.
- [ ] **CPU behavior — partial:** verify the engine state and child/projectile graph consumed by the original AI in full matches at every difficulty.
- [ ] **Story and bosses** — Compare full fights, team scaling, boss callbacks, encounter-specific presentation and route progression against the original.
- [ ] **Arcade and Endless — partial:** verify complete matches, boss behavior, retries, presentation and progression on both platforms.
- [ ] **Other single-player modes** — Verify full CPU Quick Matches, all challenge rules through completion and the separate Marie 300% encounter.
- [ ] **Tutorials and trials — partial:** verify all objective sequences, opponent behavior, restrictions, presentation and progression in the [lesson runtime](docs/lessons-and-quick-match.md).
- [ ] **Menus and extras — partial:** finish unavailable menu actions and the intended extras/gallery/replay flows.
- [ ] **Persistence — partial:** finish and validate progression, unlocks, records and local save handling beyond settings.
- [ ] **Presentation — partial:** finish original UI/text timing, camera, effects, character-specific HUDs and audio behavior.
- [ ] **Online reliability — implemented, unverified at full scope:** validate all supported characters/teams over real networks, long matches, disconnects and mixed-platform peers.
- [ ] **Platform parity — partial:** validate controllers, rendering, audio, performance and deterministic gameplay on both operating systems with real assets.
- [ ] **Release acceptance — partial:** complete the full regression and original-game comparison matrix; disclose and resolve remaining release blockers.

**Preview 8 passed 121 Windows x64 tests and 12 comparison groups against the installed original.** The [verification log](RECOMP_TASKS.md#verification-log) records the scope and remaining gaps. The [combat report](docs/combat-runtime-2026-12-14.md) covers the Training replays, 44,010 box transforms and 352,080 edge checks. The [encounter report](docs/encounter-comparison.md) covers 137,518 other comparison cases and 155 encounter starts. Full matches and Linux gameplay remain open. The [Preview 6 combat audit](docs/combat-failures-2026-12-13.md) records the earlier results.

[Detailed status, evidence and acceptance criteria](COMPLETION_CHECKLIST.md) · [Current release notes](docs/releases/0.1.0-preview.14.md)

Steam accounts, Steam invites/friends, Steam matchmaking, achievements, cloud saves and retail-client interoperability are outside this completion target. Steam Input-specific integration is also excluded; ordinary controller support remains in scope. The separate [multiplayer host repository](https://github.com/Anonnie04/skullgirls-rough-cut-host) supplies Linux and Windows host downloads.

## Install and play

Windows Setup requires 64-bit Windows 10 or 11 and asks for the original Skullgirls `data01` and `data02` folders and reads them in place. The Linux AppImage detects standard installations or accepts `--setup --game-data /path/to/Skullgirls`, including Linux `data01`-only installations. Keep the original game installed. Downloads contain no original assets.

[Windows setup and packaging](docs/windows-release.md) · [Linux setup and packaging](docs/linux-release.md)

The installers and their checksums are also available from [GitHub Packages](https://github.com/users/Anonnie04/packages?repo_name=skullgirls-rough-cut) as OCI artifacts. With ORAS installed:

```sh
oras pull ghcr.io/anonnie04/skullgirls-rough-cut-windows:0.1.0-preview.14
oras pull ghcr.io/anonnie04/skullgirls-rough-cut-linux:0.1.0-preview.14
```

Single Player → Story Mode follows all 18 routes
through their endings and post-credits scenes. Space or Z advances dialogue.
Enter or Start skips a cutscene and pauses during combat. Win to advance,
confirm after a loss or draw to retry, or press Escape during play to exit.
The [original CPU scripts](docs/original-ai.md) control the opponents.

Training → Challenges lists all 26 installed challenges. Use Up and Down to
choose one and Enter to start. At the results, S returns to the list.
In local Versus, Change Stage keeps both teams and palettes.

Audio includes original music, menu/combat effects, announcers, and available
English/Japanese character and story recordings. Help & Options → Settings
selects voices and volume levels. Recordings absent from the installed game
remain silent (Japanese voices fall back to English where available).

[Project documentation](docs/project.md)

[Steam-free multiplayer: playing and hosting](docs/multiplayer.md)

[Temporary multiplayer development host](docs/temporary-netplay-host.md)

[Recovered original multiplayer packet functions](docs/original-netplay-protocol.md)
