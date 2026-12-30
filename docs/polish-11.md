# Local check 11 · Drama gauge and Infinity Breakers

The frame viewer (local file `build/polish-11/review/index.html`) opens locally.
It groups 16 captures from keyboard-driven lessons and 19 controlled HUD
captures on each of the two data layouts. Switch between data01 and data02
to compare matching simulation ticks. The gauge appears just beneath the
health bar.

## Four defects in the lesson path

1. The fourth hit of a jumping heavy kick crossed the floor at tick 1,859.
   The lesson handler counted another combo chain, moving from stage 3 to
   5 and enabling an early escape. The first-contact check keeps the move
   in stage 3. The opponent can no longer escape before the final kick.
2. The reaction code ran the supplied meter expressions but omitted the
   stun inputs and discarded the result in slot `0x26`. Scripted lesson
   point strikes now supply the eligible gain once. The counter-hit
   subtraction, excess above the threshold, and post-stun recovery persist.
3. The opponent pressed light punch during hitstop. The handler returned
   before the transition scanner saw it, so the game awarded completion
   without the intended response. A matching regular Burst transition now
   stays with that reaction and runs when hitstop ends. Replacing the
   reaction discards its pending transition.
4. The normal and counter-hit sections each use the same six labels. A
   label-based test reported 31 distinct rows for 37 objectives. The
   keyboard check now distinguishes list replacements while retaining the
   current list on a retry. The [test](../tests/lesson_objectives.inc)
   also checks timing, actual hit or miss, gauge values and impact colors.

## Observed lesson behavior

| Lesson and input | Eligible | Punch during hitstop | Burst begins | Result |
| --- | ---: | --- | ---: | --- |
| 22 · close | 250 | 252, 255 | 259 | Connected at 269 |
| 22 · jump back | 1,146 | 1,148, 1,151 | 1,155 | Missed |
| 23 · ordinary chain | 2,101 | 2,103, 2,106 | 2,110 | Connected at 2,120 |
| 23 · counter-hit route | — | 2,770, 2,773 | — | Continued in the ordinary hurt animation |

The controlled input traces show 34 predicted contact totals matching
on each layout. The exported value agreed with the live fighter for all
3,474 ticks of Tutorial 23. The counter crossed 240 at tick 2,050, going
from 225 to 245. The next eligible chain began at 2,101 and took the
total from 275 to 290. A heavy counter-hit on the second route started
the meter at −100 and its last kick took it from 175 to 190. The final
exercise held at 145, fell to 140.625 at tick 3,405 and reached zero
at 3,432.

The focused keyboard runs of Tutorials 21–24 compared 7,191 ticks per
layout. The two regular IPS escapes account for the change in Tutorial
22 from 1,235 to 1,281 ticks. Tutorial 23 now saves after 3,474 ticks.
See the [coverage table](lesson-coverage.md) for all lesson results.

## Visual and sound checks

The authored meter uses a green fill for positive values and cyan for
negative values. It grows in opposite directions for the two players.
The glow starts at the positive limit and loops every 100 ticks. Pause,
repeated paint, a snapshot restore, practice reset and overfill are
covered by the controlled renderer checks.

The impact now distinguishes the green Drama signal from the pink IPS
signal. Each eligible contact produced a single shared effect, one
lettering child and one sound request. The parent ran through 12 poses
in 33 ticks. The letters lasted 18 ticks. All four eligible impacts per
layout used the authored cue without a second ordinary spark. Other
paths retain a fallback where the authored effect did not play.

All 19 controlled HUD captures and the six Tutorial 22 and 24 captures
matched byte for byte across layouts. Both gauge regions matched pixel
for pixel in all 16 gameplay pairs. The ten Tutorial 23 images include
differences in Valentine's portrait and costume. Her art and palette
differ in the supplied archives. The HUD atlas and relevant hit effects
match.

At tick 2,116 the combo label differs too. In the supplied English
localization file `Combo_17` resolves to “RATED R” on data01 and
“MILQUETOAST” on data02. The renderer uses the layout's own string.

Completed objective marks cover part of the impact. The original
`StrikeOn` control is 500 × 35 on a 38-pixel pitch. Both layouts agree
on the atlas and the static bands fit those bounds. The moving list
needs a separate check. There is evidence the outgoing label fades
independently of its strike in the original.

## Scope

The inspected lesson paths cover scripted point strikes. They do not
establish general IPS or Drama parity for every fighter, throw, assist,
projectile, snapped-out or always-safe escape. The sound checks above
count event requests. The renderer captures use GDI+ on Windows with
local data. The focused evidence is in `build/polish-11/live-effects`,
`build/polish-11/visuals` and `build/polish-11/strike-review`.

## Integrated Windows build

The [verification receipt](checkpoints/polish-11.json) records 184
passing Windows tests with zero skips and eleven extra checks on data01.
The same application opened, responded at 1280 × 720 and exited cleanly
with each isolated profile. The additional checks covered audio, menus,
Gallery, replays, lessons, controls, settings, the HUD, two fighters
and simulated network faults.

| Per data layout | Observed result |
| --- | --- |
| Story | 129 starting states, 283 fighter slots matched the supplied executable |
| Challenge | 26 starting states, 83 fighter slots matched |
| Tutorials and trials | 116 starts, 31 saved paths, 259 named steps |
| CPU roster | 216 matches, 184 knockouts and 32 timeouts |
| CPU simulation | 1,655,478 ticks, every match trace matched check 10 |

The Windows audio test processed 34 English and Japanese character
banks and covered 252 selection and 77 match or pause cues per layout
with muted output. All 34 local archives still matched the installed
copies. The Steam executable retained its earlier hash.

The desktop shortcut launches the verified application. The previous
executable is preserved under `build/polish-11`. The [local checklist](../COMPLETION_CHECKLIST.md)
keeps full playthroughs, live peer tests, physical input and output,
and native Linux verification open.
