Skullgirls Rough Cut - Linux x86_64 preview

Make the AppImage executable, then open it:
  chmod +x Skullgirls-Rough-Cut-*-linux-x86_64.AppImage
  ./Skullgirls-Rough-Cut-*-linux-x86_64.AppImage

Your original Steam installation is detected in the usual Linux and Flatpak
locations. For a custom Steam library, use the folder picker (Zenity or KDialog)
or run:
  ./Skullgirls-Rough-Cut-...AppImage --setup --game-data "/path/to/Skullgirls"

Either the original game folder, data01 or data02 can be selected. A Linux
installation with only data01 is supported. Keep the original game installed.
No original executable, artwork, archives or audio are distributed or modified.

Configuration and audio preferences live under:
  ${XDG_CONFIG_HOME:-$HOME/.config}/skullgirls-rough-cut
Use --setup again after moving the original game. --validate-data checks the
selected archives without opening a window. --help lists the diagnostic options.

The AppImage is portable; no administrator installation is needed. Delete the
AppImage to remove the application. Settings can be removed separately.
If FUSE is unavailable, use the AppImage runtime's --appimage-extract-and-run
option. You still need working host OpenGL graphics drivers and system fonts.

Built for x86_64 Linux with glibc 2.35 or newer (Ubuntu 22.04 baseline).
SDL2, Cairo and FAudio dependencies are bundled; graphics drivers stay on the host.
Keyboard: arrows move, A/S/D punch, Z/X/C kick, Enter confirms, Escape goes back.
This is an unofficial work in progress; gameplay parity and online multiplayer
coverage remain incomplete. The included COMPLETION_CHECKLIST.md records
delivered features and remaining work. Source and limitations:
https://github.com/Anonnie04/skullgirls-rough-cut
