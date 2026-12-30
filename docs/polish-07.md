# Main menu motion and visual checks

The supplied character selection layout refers to a city texture with
“placeholder” in its name. It belongs to that scene. The remake also used it
as a static background on the title, main menu and submenus. The original
menu has its own scene in `ui/Win/Main.gbs`.

## Scene and timing

The original menu handler at `0064ED90` starts the BG and Lights clips
together. The two source animation ranges have inclusive ends. At 60 ticks
per second, BG wraps after tick 4,998 and Lights wraps after tick 2,159.
The clips run independently. The renderer uses the supplied keyframes for
three city layers and a fade, a window frame, 14 rotating lights, the fixed
spotlight and the final dimming layer. The foreground film and menu choices
remain separate.

The [background renderer](../src/menu_backdrop.inc) keeps the static
composition as a fallback if optional art cannot be loaded. The test changes
one path in a private scene copy to exercise that case. No installed archive
is modified. Character and stage selection keep their own rendering path.

## Verification

- Both layouts passed the [renderer checks](../tests/menu_render_moves_test.cpp),
  including the clip ranges, independent wrap, texture retention, motion,
  foreground and fallback. The Windows test compares software and Direct3D
  output at two moments in each of 15 scenes and visits the roster and color
  previews on both sides.
- The local comparison at `build/polish-07/review/index.html` has 18 capture
  points, two layouts and two builds. Each of the 18 captures agreed across
  layouts for each build. Team size and fighter selection also agreed between
  builds after the fixture synchronized the nameplate and menu clocks.
- Across the light loop edge the whole-image mean absolute RGB change was
  0.70 on a 0–255 scale. Across the city edge it was 0.41. Both were in range
  of adjacent ticks. The values measure the project renderer, including the
  animated foreground.
- The [keyboard runs](lesson-coverage.md) still match check 06 on both layouts.
  The 20 paths include 93 named steps. Check 05 separately records all 116
  lesson starts and the opening states of 129 Story and 26 Challenge fights.

## Offscreen timing

The Windows Release renderer measured 100 main menu frames per build after
10 warm-up frames, using a 1280×720 Direct3D target and waiting for GPU
completion. Median draw time went from 0.459 ms in check 06 to 0.526 ms
in check 07. The 95th percentile was 0.581 and 0.584 ms respectively.
This excludes simulation, display presentation and VSync.

## Sound

A private diagnostic copy of the current audio code muted its XAudio2
mastering voice before the playback checks. It processed samples from 34
English and Japanese character banks per layout. Announcers, Story speech,
music intro and loop queuing, pause, resume and reset also passed. The mute
applied to the diagnostic process alone. The local evidence is in
`build/polish-07/audio/muted-data01.log` and `muted-data02.log`.

## Scope

The menu uses elapsed host animation time. Its exact phase after a long pause
or interruption has no reference comparison. The visual checks compare the
two builds, the supplied data layouts and rendering backends. They do not
establish frame-by-frame equivalence with live Steam output. Physical
controllers, native Linux, speaker output and remote network play remain open.
