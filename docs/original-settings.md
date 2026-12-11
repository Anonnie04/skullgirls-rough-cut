# Original settings menu recovery (2026-12-10)

Help & Options now opens the original configuration-driven Settings and Video
Settings pages. Settings reads all 16 active rows from `options.ini`; Voice
Settings reads `voiceSettings.ini`; Video Settings reads `videoOptionsSTEAM.ini`.
The previously unavailable settings have working runtime consumers. The frames
come from the installed `Options/MainOptions_B` texture; text/layout remain part
of the reconstruction.

## Original functions checked and adapted

Reference: `output/SkullGirls.cpp`, from original executable SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
Reviewed raw function fragments are retained locally in `output/settings-audit`.
The implementation translates the behavior into the current runtime interfaces;
it does not execute Ghidra pointer arithmetic or original-process addresses.

| Original function | Runtime behavior |
| --- | --- |
| `FUN_00678fd0` | File-order Option/Type/Text/Keyword/Choice/DefaultChoice parsing, voice variants, commented-row exclusion, Restart flag. |
| `FUN_00678090` | Choice indices wrap from negative to last and from overflow to zero; immediate audio changes. |
| `FUN_005b4690`, `FUN_005b4500`, `FUN_005b45c0` | Integer percent master/music/effects gains; master multiplies the existing effects/music/voice buses. |
| `FUN_005b4780` | `Yes` mutes every audio source while unfocused and restores configured gains on focus gain. Playback clocks continue while muted. Windows and SDL focus events use the same policy. |
| `FUN_005b4c70` | Centered 16:9 viewport scaled by percent, native .7–1 clamp. Applied at final presentation in D3D, GDI and SDL/OpenGL paths. |
| `FUN_005b4ac0`, `UIHudHandler` | Select `Tournament_Mode_On/Off` from `InGame.gbs`. Per-side win text uses the authored group/child transforms. Other unimplemented ranked/leader data is not invented. |
| `FUN_005b67a0`, `FUN_00519490` | GGPO integer delay; offline input history; online extra delay is `max(offline - GGPO, 0)`. Histories contain local physical samples and stay outside rollback. Prediction stalls do not consume samples. Dummy/AI automation is applied afterward. |
| `FUN_005b4f60` | Default/English/Japanese/Spanish/German/French/Italian/Portuguese select installed en/jp/es/de/fr/it/pt localization. Native Restart setting is honored on next startup. Default uses the system locale with English fallback. |
| `FUN_0057bd80`, `FUN_005ef440` | Yes uses negotiated opponent character voice preferences; No uses local preferences. Per-side independent bank caches allow the same character to have different languages/alternates on each side; helper sounds retain emitting-side routing. |
| `FUN_00613cd0`, `FUN_0060fae0` | Story Autoplay On/Off gates dialogue progression on real speech completion and retains the English .66-second / Japanese .85-second post-speech interval. Missing recordings remain silent; manual advance remains available. |
| `FUN_00691d90`, `FUN_00692700`, `FUN_006934c0` | Separate fullscreen/windowed resolution choices, windowed/fullscreen/borderless mode, 3D/2D stage backgrounds, and staged Apply Settings. Rejected backend modes leave saved working settings intact. |
| `FUN_005b9880` | Solo/team best-of N converts to `N / 2 + 1` wins. |
| `FUN_0058a190`, `FUN_0062e520` | Selected solo/team limit initializes the 125-tick clock. Infinity disables countdown and displays ∞. |

## Persistence and integration

Preferences remain in Rough Cut's existing separate preferences file, using
`setting.<native-key> <value>` entries. Original saves/assets are read in place.
Existing Rough Cut audio choices are retained until changed or restored. Restore
Defaults resets game/audio settings, including the configured native voice defaults,
while preserving separately applied video
settings, matching the original game/video settings separation.

Video changes are staged until Apply Settings. Windows enumerates display modes,
changes the window/display through Win32, and restores an exclusive display mode
on shutdown. SDL has equivalent window/fullscreen APIs. The 2D/3D choice is used
when the next stage loads; existing fallback stages retain their flat artwork.

Localization applies to original keyed UI strings, command lists, stage names,
and story dialogue. Explicit UI keys override identical English dialogue text.
Some reconstruction-specific hints and bitmap lettering remain English.

GGPO and opponent voice settings use the existing session/peer adapters. Live
Steam transport, authenticated preference exchange and matchmaking remain the
project's existing unfinished work. No replacement wire protocol was added.
Native cutscene partial-line reveal timing and every menu animation are not
claimed as complete parity; this change uses the existing whole-line story
renderer and the original speech-completion/autoplay policy.

## Validation

`settings-moves-test` exercises every settings consumer, native navigation,
persistence, defaults, localization after restart, video staging/apply/rejection,
input history, focus policy, tournament placement and speech-gated autoplay.
It renders root, scrolled root, voice, Spanish and video pages. `settings-data-test`
checks native viewport geometry, all seven installed localization files, short
input taps, delay reset/subtraction, audio policy and both tournament timelines.
`audio-settings-test` uses silent live sources to verify XAudio2 master gain,
focus mute/restore, separate peer bank routes and real speech duration. GGPO
unit tests cover delayed-sample rollback convergence and lifecycle/stalls.

Linux source paths were updated; a Linux build and physical fullscreen mode
switching have not been tested in this Windows session.

Windows Release validation completed: all 11 affected CTest cases passed
(netplay, audio-data, audio-routes, settings-data, audio-settings, settings-moves,
versus-moves, controller-moves, voice-moves, netplay-moves, story-moves).
The final settings render check passed after correcting native voice-label fit.
The root, scrolled root, voice, Spanish and video pages were visually inspected.
The packaged runtime executable matches the Release executable. Changes are local.
