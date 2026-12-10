# Skullgirls: Rough Cut

This project is a work in progress.

Windows installers and Linux AppImages are available on the [Releases page](https://github.com/Anonnie04/skullgirls-rough-cut/releases).
The current update is [0.1.0 Preview 4](https://github.com/Anonnie04/skullgirls-rough-cut/releases/tag/v0.1.0-preview.4),
with [release notes and known limitations](docs/releases/0.1.0-preview.4.md).
Windows Setup asks for your original Skullgirls `data01` and `data02` folders and reads
them in place. Keep the original game installed. No original game assets are
included. See [Windows release packaging](docs/windows-release.md).

The Linux x86_64 AppImage detects the original Steam game or lets you select
its folder, including Linux installations with only `data01`. See
[Linux AppImage setup and packaging](docs/linux-release.md).

Single Player → Story Mode previews all 18 original story routes, including their
endings and post-credits scenes, using your local game assets. Space/Z advances
dialogue; Enter/Start skips a cutscene; Escape returns to the menu. Enemies use a
temporary idle AI, and special/boss encounters offer a continue checkpoint.
Audio includes original music, menu/combat effects, announcers, and available
English/Japanese character and story recordings. Help & Options → Settings
selects voices and volume levels. Recordings absent from the installed game
remain silent (Japanese voices fall back to English where available).

[Project documentation](docs/project.md)
