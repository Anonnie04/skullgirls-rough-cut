# Windows preview installer

The Windows installer is a per-user installation for Windows 10/11. It includes
the Win32 Release executable, SDL3 controller runtime, app-local Visual C++
runtime DLLs, redistribution notices and an uninstaller. It contains no original
game archives, artwork, audio, executable or generated decompiler output.

Setup asks for two directories: the original `data01` and `data02`. It suggests
the standard Steam location when available and remembers previous selections.
Each must contain the nine core archives required by `is_runtime_data`; duplicate
selections and installation inside the original game directory are rejected.
Setup saves absolute UTF-8 paths to `game-data.ini` beside the application.
The game checks both locations on startup and uses `data02` for play. Missing
paths produce an instruction to rerun Setup, rather than silently loading a
different installation. Archive presence is checked, not whole-depot hashes.

Audio preferences are saved beside Rough Cut when installed through Setup.
Uninstall removes Rough Cut and its path configuration, leaving the original
game and user audio preferences untouched. Rerun Setup after moving the original
game. The preview is unsigned; Windows may show an unknown-publisher prompt.

## Building

Run the `Windows release installer` workflow manually with a version such as
`0.1.0-preview.5`. It uses the existing Inno Setup compiler on `windows-2022`,
builds Win32 Release from that commit, runs asset-independent CTest cases, and
uploads a versioned installer artifact with `SHA256SUMS.txt`. Version tags
trigger the workflow with the tag’s version.

For a local build, use Visual Studio 2022, CMake and Inno Setup 6:

```powershell
cmake -S . -B build-release -A Win32 -DBUILD_TESTING=ON
cmake --build build-release --config Release --parallel 4
ctest --test-dir build-release -C Release --output-on-failure
./scripts/package-windows.ps1 -Version 0.1.0-preview.5
```

The package script uses a fresh payload directory, copies only the selected
application and dependencies, verifies the pinned SDL download and emits the
installer SHA-256. The `build-release*` output remains ignored by Git.

Silent testing supports `/VERYSILENT /SUPPRESSMSGBOXES /NORESTART`, `/DIR=...`,
`/DATA01=...` and `/DATA02=...`. A silent install never starts the game. Run
`skullgirls-main-menu.exe --validate-data` to check the installed configuration
without opening a game window (exit 0 for valid locations, 1 otherwise).
Runtime path tests cover spaces, Unicode, missing folders, duplicate folders,
relative-path rejection and explicit diagnostic overrides.

Before publishing, test the downloaded artifact with local original data,
launch it, test invalid paths, and uninstall it. Releases should be marked as
pre-releases while gameplay parity remains incomplete. Linux binaries and a
Linux installer are not part of this Windows release workflow.

Installer reference: [Inno Setup custom directory pages](https://jrsoftware.org/ishelp/topic_isxfunc_createinputdirpage.htm)
and [UTF-8 configuration output](https://jrsoftware.org/ishelp/topic_isxfunc_savestringstoutf8file.htm).
