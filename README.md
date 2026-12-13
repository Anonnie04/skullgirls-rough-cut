# Skullgirls: Rough Cut

Unofficial reconstruction of Skullgirls 2nd Encore. **Work in progress; full original-game parity is not complete.** Requires your own original game assets.

**Latest preview: [0.1.0-preview.7](https://github.com/Anonnie04/skullgirls-rough-cut/releases/tag/v0.1.0-preview.7)** · [Windows x64 installer](https://github.com/Anonnie04/skullgirls-rough-cut/releases/download/v0.1.0-preview.7/Skullgirls-Rough-Cut-0.1.0-preview.7-windows-x64-setup.exe) · [Linux AppImage](https://github.com/Anonnie04/skullgirls-rough-cut/releases/download/v0.1.0-preview.7/Skullgirls-Rough-Cut-0.1.0-preview.7-linux-x86_64.AppImage) · [Checksums](https://github.com/Anonnie04/skullgirls-rough-cut/releases/download/v0.1.0-preview.7/SHA256SUMS.txt)

## Completion checklist

The goal is the original game's supported observable behavior on Windows and Linux, **excluding Steam integration**. A working feature or passing regression test does not, by itself, establish retail parity. Checked items below are specific delivered milestones; unchecked items are the remaining completion requirements.

### Delivered milestones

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
- [x] Bounded original-code comparisons for shared physics, damage and capture behavior, documented with their limits.

### Preview 7 verification (13 December 2026)

- [x] **Arcade and Survival route rules (M04/M05)** — Verified the nine-fight Arcade route, two 18-fight Survival loops, health recovery and teammate revival in the Windows development build. [Test results and remaining work](COMPLETION_CHECKLIST.md#modes-and-user-facing-systems).

- [x] [Script flag handling](docs/script-flags.md) for captured fighters and last contacts passed 39,008 dispatcher comparisons, including 96 word-write cases.

The Windows x64 gameplay test passed. The separate Win32 build failed during Arcade testing and is excluded from Preview 7.

### Development after Preview 7

- [x] Loaded objective lists for all 44 installed tutorials and 72 trials. Completed Basic Attacks with live inputs and verified that its saved progress reopens on Windows x64.

These [local changes](docs/lessons-and-quick-match.md) are outside the Preview 7 downloads.

### Required before calling the recomp complete

- [ ] **Combat — partial:** verify every character's moves, cancels, collisions, throws, damage, meter and defensive systems against the original.
- [ ] **Character callbacks — partial:** finish the known specialized move/resource/projectile callbacks listed in the [character checklist](COMPLETION_CHECKLIST.md#characters).
- [ ] **Team combat — partial:** finish and compare assist/tag/DHC/revival, incoming, KO and timeout edge cases for all team sizes.
- [ ] **CPU behavior — partial:** verify the engine state and child/projectile graph consumed by the original AI in full matches at every difficulty.
- [ ] **Story and bosses — partial:** replace preview checkpoints with authentic BossMarie and scripted encounter behavior; complete encounter overrides and presentation.
- [ ] **Arcade and Endless — partial:** original routes, Boss Marie, recovery, retries and credits are included in Preview 7; complete full match/presentation/progression parity and Linux verification.
- [ ] **Other single-player modes — partial:** verify the development build’s CPU Quick Match, five challenges and Marie 300% encounter. Finish remaining challenges, rules and results.
- [ ] **Tutorials and trials — partial:** verify all objective sequences, opponent behavior, restrictions, presentation and progression in the [development build](docs/lessons-and-quick-match.md).
- [ ] **Menus and extras — partial:** finish unavailable menu actions and the intended extras/gallery/replay flows.
- [ ] **Persistence — partial:** finish and validate progression, unlocks, records and local save handling beyond settings.
- [ ] **Presentation — partial:** finish original UI/text timing, camera, effects, character-specific HUDs and audio behavior.
- [ ] **Online reliability — implemented, unverified at full scope:** validate all supported characters/teams over real networks, long matches, disconnects and mixed-platform peers.
- [ ] **Platform parity — partial:** validate controllers, rendering, audio, performance and deterministic gameplay on both operating systems with real assets.
- [ ] **Release acceptance — partial:** complete the full regression and original-game comparison matrix; disclose and resolve remaining release blockers.

**Last full local gameplay audit (Preview 6): 60/63 passed.** All three recorded failing checks now pass in local follow-ups: Beowulf intro recovery, Beowulf combat and Umbrella combat. The combat work fixes a false Beowulf landing and corrects an Umbrella hit-fixture assumption with explicit hit/whiff coverage. These focused reruns do not imply a new full-suite pass count. [Combat evidence and limits](docs/combat-failures-2026-12-13.md).

[Detailed status, evidence and acceptance criteria](COMPLETION_CHECKLIST.md) · [Current release notes](docs/releases/0.1.0-preview.7.md)

Steam accounts, Steam invites/friends, Steam matchmaking, achievements, cloud saves and retail-client interoperability are outside this completion target. Steam Input-specific integration is also excluded; ordinary controller support remains in scope. The separate [multiplayer host repository](https://github.com/Anonnie04/skullgirls-rough-cut-host) supplies Linux and Windows host downloads.

## Install and play

Windows Setup requires 64-bit Windows 10 or 11 and asks for the original Skullgirls `data01` and `data02` folders and reads them in place. The Linux AppImage detects standard installations or accepts `--setup --game-data /path/to/Skullgirls`, including Linux `data01`-only installations. Keep the original game installed. Downloads contain no original assets.

[Windows setup and packaging](docs/windows-release.md) · [Linux setup and packaging](docs/linux-release.md)

The installers and their checksums are also available from [GitHub Packages](https://github.com/users/Anonnie04/packages?repo_name=skullgirls-rough-cut) as OCI artifacts. With ORAS installed:

```sh
oras pull ghcr.io/anonnie04/skullgirls-rough-cut-windows:0.1.0-preview.7
oras pull ghcr.io/anonnie04/skullgirls-rough-cut-linux:0.1.0-preview.7
```

Single Player → Story Mode previews all 18 original story routes, including their
endings and post-credits scenes, using your local game assets. Space/Z advances
dialogue; Enter/Start skips a cutscene; Escape returns to the menu. Regular
enemies run the original character Lua AI, and special/boss encounters offer a
continue checkpoint. Training's CPU difficulty uses the same scripts. See
[original CPU opponent support](docs/original-ai.md).
Audio includes original music, menu/combat effects, announcers, and available
English/Japanese character and story recordings. Help & Options → Settings
selects voices and volume levels. Recordings absent from the installed game
remain silent (Japanese voices fall back to English where available).

[Project documentation](docs/project.md)

[Steam-free multiplayer: playing and hosting](docs/multiplayer.md)

[Temporary multiplayer development host](docs/temporary-netplay-host.md)

[Recovered original multiplayer packet functions](docs/original-netplay-protocol.md)
