# KO, time-out and draw presentation

Local follow-up to Preview 7, 13 December 2026. No publication is part of this
pass. The original artwork, fonts and translations are read from the user's
installed archives.

## Original outcome routing

`UIHudHandler::OnMessage` (`FUN_00636210`, case `0x16`) selects these native
outcomes and localization keys:

| Outcome | Header key | Footer key |
| --- | --- | --- |
| Player 1 wins by time-out (1) | `P1WinByTO` | `TimeOut` |
| Player 2 wins by time-out (2) | `P2WinByTO` | `TimeOut` |
| Time-out draw (3) | `DrawTop` | `Draw` |
| Player 1 wins by KO (4) | `P1Win` | Remaining-life caption |
| Player 2 wins by KO (5) | `P2Win` | Remaining-life caption |
| Double KO (6) | `DoubleKOTop` | `DoubleKO` |

KO footer thresholds are `<10`, `<25`, `<35`, `<50`, `<75`, `<100` and Perfect.
They select `WinnerLife1`, `10`, `25`, `35`, `50`, `75` and `100` respectively.
The original non-Perfect branch caps the percentage at 99; a rounded percentage
does not independently grant Perfect. The host's Perfect decision checks every
winning team member. Time-outs and tied outcomes cannot select Perfect.

## Scene, fonts and clock

The reconstruction uses the existing `PrePostHud.gbs` Round Win scene for all
six outcomes. It now draws `Win Header` and `Win Footer` as native labels rather
than adding separate generic KO, time-out and winner text. The labels retain
their original bounds, pivots, alignment, glyph advances and bearings, color,
and `TLBL` animation tracks. Their authored fade is invisible through frame 33,
fully visible at 46 and invisible again at 207.

The scene's `RityRemix Ingame Hud` font and all four pages of its Japanese
counterpart are loaded from the original DDS atlases. English, Japanese,
Spanish, German, French, Italian and Portuguese captions use the selected
settings localization, with original English captions as fallback. This is a
renderer for the ending's single-line labels, not a complete implementation of
every Otter label layout feature.

One 208-tick ending clock starts when the final outcome is known. It continues
through the host's knockout-recovery/results phase change rather than replaying
the animation from frame zero. Outcome, life-caption choice, Perfect state and
clock are copied in combat snapshots. Pause stops the clock; a new match clears
it. Any lingering match-start graphic is cancelled when the ending begins.
Existing rematch/next-round/exit controls remain available in results.

## Verification

```sh
cmake --build build-netplay-host --config Release --target presentation-preview-check -j 4
ctest --test-dir build-netplay-host -C Release --output-on-failure -R "^(round-end|resource-hud|hud-moves|intro-moves|match_start-moves|versus-moves|netplay-moves)$"
```

- `round-end`: all six native outcome keys, every life-caption threshold,
  Perfect restrictions and the complete ending-clock lifecycle, without assets.
- `match_start-moves`: original font pages and glyph bounds, native label fade
  keys, translated glyph coverage and rendered label pixels in all seven
  languages; KO/time-out/draw/double-KO handoffs, pause, snapshots, reserve damage
  and clock completion. An optional output directory renders both English and
  Japanese examples of each outcome, plus ordinary and Perfect animation keys.
- Existing HUD, intro, Versus and rollback checks cover adjacent behavior.

### Results

All seven focused checks passed on Windows x64. The six CTest checks completed
in 40.64 seconds; the final asset-backed match-start/ending check also passed
after the Japanese whitespace fix. English and Japanese outcome PNGs were
visually inspected. ASCII and full-width Japanese spaces retain their advances
without drawing placeholder atlas cells.

The rebuilt executable and `runtime/skullgirls-main-menu.exe` match SHA-256
`270FCE7428F8DC21838CD31635A9D483E7B1E5AD9CC879F4A41D21AC9C93F526`.
Local rendered examples are under `output/hud-audit/round-ending-preview/`;
original assets and these images are not committed. This was a focused
regression pass, not a rerun of the complete asset-backed gameplay suite.

## Limits

The outcome table, captions, font data and scene animation are reference-backed.
The start of the ending is wired to the host's final-outcome event; the complete
original game's combat-to-UI event latency and knockdown/camera/audio ordering
still need captured-match comparison. KO settlement, team rules and full character combat parity are not certified
by these presentation checks.
The result-choice prompt still uses the reconstruction's text renderer. Native
Linux asset-backed and physical display/audio checks remain independent work.

## Combat follow-up

The previously recorded Beowulf/Umbrella combat failures are addressed in the
[13 December combat follow-up](combat-failures-2026-12-13.md). Those checks pass
locally; their scope remains distinct from full presentation or combat parity.
