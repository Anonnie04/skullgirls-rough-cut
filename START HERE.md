# Play and test Rough Cut

**Double-click `Skullgirls - Play Latest` on your desktop.**

From this project folder, double-click **[PLAY.cmd](PLAY.cmd)**.
Both entries launch **[runtime/skullgirls-main-menu.exe](runtime/skullgirls-main-menu.exe)**
with the runtime folder as the working directory, using the adjacent original data.

## Which build is this?

The staged human-testing build uses **Preview 13 source**, with the locally
validated Windows executable. It passed **181/181 full Windows tests**.
Dahlia's result animation completes, the chair draws behind her, and leftover
bomb sonar ends on results; the separate focused pass covered 24 bot matches
and 56 outro comparisons across both data sets.

[Preview 13 downloads](https://github.com/Anonnie04/skullgirls-rough-cut/releases/tag/v0.1.0-preview.13)
are built by CI from the tagged source. Their executable/package hashes differ
from this local build; the [release receipt](docs/checkpoints/preview13.json)
keeps both identities and checks separate.

The online recorder is included with focused online/offline regressions passing.
Broader replay acceptance, per-build/data identification, the original Arcade
continue menu and Peacock's close-range barrage contact ordering remain open.

Application SHA-256:
`974a1bfd2348d163c6c05d20ed0664ede6c76618494aff780df7c38d5d06d18b`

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
