# Play and test Rough Cut

**Double-click `Skullgirls - Play Latest` on your desktop.**

From this project folder, double-click **[PLAY.cmd](PLAY.cmd)**.
Both entries launch **[runtime/skullgirls-main-menu.exe](runtime/skullgirls-main-menu.exe)**
with the runtime folder as the working directory, using the adjacent original data.

## Which build is this?

**Rough Cut · Local check 20 · 30 December 2026** passed all **185 Windows tests**.
This build includes fixes to repeated sounds, reserve health rows, Arcade
continues, replay controls and version warnings, menu navigation, settings
and Boardwalk scenery. The second pass also covers selection sounds,
Gallery and Story returns, Challenges, keyboard remapping and animated stages.
Local check 03 includes the Linux panel-edge correction and an expanded
Linux test runner. Windows uses the corresponding new build identifier.
Local check 20 restores seven Training options, New Meridian's street
reflections, background motion and impact reactions. It also repairs
controller assignment and lesson menus. Keyboard tests finished 39
tutorials and 18 trials across 814 steps. The most recent full Story
and Challenge playthroughs used [check 19](docs/polish-19.md).
See the [receipt](docs/checkpoints/polish-20.json),
[test notes](docs/polish-20.md) and [lesson checklist](docs/lesson-coverage.md)
for coverage and remaining work.

[Preview 14 downloads](https://github.com/Anonnie04/skullgirls-rough-cut/releases/tag/v0.1.0-preview.14)
are built separately by GitHub Actions from the tagged source. Verify
those files with the release's `SHA256SUMS.txt`. The hash below identifies
the local executable used for the game data checks.

Application SHA-256
`3f1d86561b9fec5da9392b3ab2776799b89f0fcdd0db7d0f40ab28c0c7f4fe98`

[Patch validation](docs/dahlia-user-report-2026-12-29.md) · [Earlier checkpoint](docs/replay-ui.md) · [Known Peacock follow-up](docs/peacock-user-report-2026-12-29.md)

## Where things live

| Location | Purpose |
| --- | --- |
| Desktop shortcut / `PLAY.cmd` | Start human testing. |
| `runtime/` | Staged playable build, dependencies and local original assets. |
| `src/` | Game source code. |
| `tests/` and `scripts/` | Automated checks, original comparisons and development tools. |
| `docs/` | Findings, checkpoints and release notes. |
| `COMPLETION_CHECKLIST.md` | Remaining acceptance requirements. |
| `RECOMP_TASKS.md` | Work queue and handoff. |
| `build/`, `build-*`, `output/` | Developer builds, test executables and historical evidence. |

**Do not choose a game executable by browsing `build/Release`.** That directory
contains the old 14 December Win32 build. Historical binaries stay in place
because comparison receipts and build caches refer to their exact paths.

## Keeping the launch entry current

After a new build passes its required checks, stage its application and matching
dependencies in `runtime/`, preserve settings/saves/assets, and update this build
record. The desktop shortcut and `PLAY.cmd` keep working without changing paths.
Do not promote a binary solely because its timestamp is newer.
Ordinary CMake builds now leave this executable alone. The opt-in
`SKULLGIRLS_STAGE_RUNTIME` switch bypasses that separation and should stay OFF
for development and test builds.

`scripts/prepare-runtime.ps1` is a legacy asset-copy/developer tool; its default
`build/Release` source is not the current human-testing checkpoint. It is not the
routine update command for this staged build.

If the project moves, recreate the desktop shortcut with:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/create-play-shortcut.ps1
```

When reporting a bug, include the build identifier above, mode, fighters, inputs,
spacing and what happened. This avoids comparing reports from different binaries.
