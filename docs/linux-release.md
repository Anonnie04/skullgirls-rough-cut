# Linux AppImage

The Linux preview is a portable x86_64 AppImage, built on Ubuntu 22.04 for
glibc 2.35 or newer. It includes the native SDL2/Cairo executable, FAudio and
its bundled shared-library dependencies, an original application icon and
redistribution notices. Host OpenGL drivers and system fonts are required.
No original Skullgirls executable, decompiler export, archives, artwork or audio
are included.

## Playing

Download the Linux `.AppImage` from the [GitHub Releases page](https://github.com/Anonnie04/skullgirls-rough-cut/releases),
then make it executable and launch it:

```bash
chmod +x Skullgirls-Rough-Cut-0.1.0-preview.10-linux-x86_64.AppImage
./Skullgirls-Rough-Cut-0.1.0-preview.10-linux-x86_64.AppImage
```

The release also includes `SHA256SUMS.txt` covering the Windows installer and
Linux AppImage. Download it beside the AppImage to verify the download with
`sha256sum --check --ignore-missing SHA256SUMS.txt`. Successful **Linux AppImage**
Actions runs retain a versioned `linux-appimage-<version>` ZIP artifact.

The launcher detects standard, Snap and Flatpak Steam installations. For a
custom Steam library it offers a folder picker when Zenity or KDialog is
available. It also supports terminal setup:

```bash
./Skullgirls-Rough-Cut-0.1.0-preview.10-linux-x86_64.AppImage \
  --setup --game-data '/path/to/steamapps/common/Skullgirls'
```

Choose the original game directory or a `data01`/`data02` directory. The Linux
depot's `data01`-only layout is supported; when both complete data directories
are present, `data02` is preferred. The nine core archive files are checked for
presence. The original game stays in place and is read directly.

The selected path and audio preferences are stored in
`${XDG_CONFIG_HOME:-$HOME/.config}/skullgirls-rough-cut`. The saved path is plain
text and is never executed as shell code. Run `--setup` again after moving the
original game. An invalid saved path produces an error rather than silently
switching to a different installation. Setup does not start the game.

`--validate-data --game-data /path` checks the folder without a game window or
writing settings; `--help` lists the other diagnostic options. For systems
without FUSE, the runtime supports `--appimage-extract-and-run`. This AppImage
needs no administrator installation. Delete the AppImage to remove it; settings
can be removed separately from the user's configuration directory.

## Building

Run **Linux AppImage** manually in GitHub Actions with a version such as
`0.1.0-preview.10`. It builds from that commit, runs all asset-independent CTest
cases and launcher tests, packages the executable, checks the extracted package
without FUSE using synthetic archive paths, and uploads the AppImage together
with `SHA256SUMS.txt`. Version tags trigger the workflow with the tag’s version.
The `codex/linux-appimage` branch also triggers this workflow for implementation
validation.

For a local Ubuntu 22.04 x86_64 build:

```bash
sudo apt-get install build-essential cmake ninja-build pkg-config libsdl2-dev \
  libcairo2-dev libgl1-mesa-dev libfaudio0 libcurl4-openssl-dev ca-certificates \
  openssl desktop-file-utils patchelf curl shellcheck
cmake -S . -B build-release-linux -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build-release-linux --parallel 2
ctest --test-dir build-release-linux --output-on-failure --parallel 2
python3 tests/linux_apprun_test.py
bash scripts/package-linux.sh 0.1.0-preview.10
```

The optional second/third packaging arguments select the build/output
directories. Use a fresh output payload directory for each packaging attempt.
Only the executable, launcher, desktop metadata, icon, libraries and notices
are copied. The package script rejects original archive/image/art files.

Packaging tools are pinned and verified by SHA-256: linuxdeploy
`1-alpha-20251107-1`, appimagetool `1.9.1`, and the AppImage runtime `20251108`.
Build tools are extracted before use, so CI does not require a FUSE device.
The AppDir and build-tool cache remain under ignored `build-release-linux-packages`.
Library copyright notices and common license texts are retained from the
Ubuntu build environment, alongside GGPO, FAudio-header and runtime notices.

## Validation boundaries

The first successful package was built in [Linux AppImage run 3](https://github.com/Anonnie04/skullgirls-rough-cut/actions/runs/47109810630)
from commit `0e4acf51d21df6c90d969a8c9aa3aabcedef58c0`. All 10 Linux CTest
cases and all 10 launcher tests passed, followed by AppImage extraction,
headless data-folder validation and loading the bundled FAudio library.
The downloaded AppImage's SHA-256 was verified against its packaged checksum:
`e159f1426f6848479a277d7419fa364da78da8c7840cb0db48b887b149a2a86c`.

The Linux drawing adapter also supports the current HUD's integer clipping,
const brushes, source-over compositing and interpolation state. Its headless
`linux-platform-test` verifies partial transparent clears, nearest/bilinear
scaling and nested state restoration using synthetic Cairo surfaces.

The launcher tests exercise Steam/Flatpak discovery, `data01`-only installs,
`data02` preference, saved configuration, spaces/Unicode/shell-special characters,
invalid paths, GUI selection/cancellation and headless validation. The packaged
binary's `--validate-data` returns before SDL/OpenGL initialization. The package
check also loads bundled FAudio independently.

CI does not contain proprietary archives, so its synthetic-file check verifies
archive presence and startup plumbing. It does not establish original-asset
rendering, live controllers, audio-device playback or every Linux distribution's
compatibility. The existing Linux `--smoke-test` can exercise rendering with a
local original installation and working OpenGL. Gameplay and online parity
remain incomplete.

References: [AppDir and AppRun layout](https://docs.appimage.org/packaging-guide/manual.html),
[linuxdeploy dependency packaging](https://docs.appimage.org/packaging-guide/from-source/linuxdeploy-user-guide.html),
[appimagetool and runtime selection](https://github.com/AppImage/appimagetool/tree/1.9.1).
