# Check 08 · Returning to menus and completing lessons

## A single button could save and preview twice

In Controls, assigning Right to the controller's A button gave one physical
press two meanings in Voice Settings. The frontend sent Right and then
Confirm to the announcer row. The selection advanced twice. Both changes
configured audio, tried to write settings and requested the same preview.
Mapping Right to B changed the value just before cancelling.

The fix gives the fixed menu command priority over a direction from the
same button on that poll. A separate D-pad press still reaches the menu.
The held direction keeps its original repeat timer. The original command
handler at `0066E970` resolves one command per pane. Choosing fixed button
priority for this overlap is a project decision. The input tests use
synthesized controller samples, saved bindings and the Windows event handler.

| Input on the announcer row | Preview calls before | Preview calls after |
| --- | ---: | ---: |
| Remapped A, one poll | 2 | 1 |
| Remapped A, save path blocked | 2 | 1 |
| Remapped B, one poll | 1 | 0 |
| Remapped B, save path blocked | 1 | 0 |
| Remapped A, held for 25 polls | 4 | 3 |

The held case dispatched the first press and repeats at offsets 18 and 24.
Release and press worked again. An independent D-pad repeat and a simultaneous
confirm both reached the menu. The tests also checked Difficulty, Master Volume
and Video, and the configured medium punch key now backs out of Voice and
Video Settings. The common cancel packet in `004587A0` merges medium punch
and medium kick.

Preview counts measure requests. A separate muted Windows XAudio2 check
measures playback progress. The test mutes only its own mastering voice
and leaves the game's normal audio and the system volume alone.
The audio output check and the keyboard lesson runs now run under CTest.

## Returning to the main menu

The supplied executable releases the menu background at `00652480`
through `0064ECA0`. On a later activation, `0064ED90` starts the BG and
Lights clips at frame zero. The project had kept using elapsed time since
launch, skipping the city fade on return.

An isolated x86 check recorded the original guard changes and clip starts.
It called the dispatch and activation code with graphics and unrelated
manager calls replaced by recording stubs. Cancelling Controller Choice
(mode 21) retained the guard. Accepting it (mode 22) or launching a
Challenge (message 9) invalidated it. An extra activation on the same
handler started no new clips.

On the project side, opening options and cancelling controller selection
preserve the scene. Leaving a full mode starts the background again.
Returning to the replay list, resuming a paused fight and nested Gallery
transitions do not restart the city prematurely. The title and foreground
continue on their own clocks.

The local comparison (local file `build/polish-08/review/index.html`) pairs project
renders at ticks 0, 24, 81, 120, 2,160 and 4,999 after a simulated return.
The twelve PNGs were identical on the two layouts. A separate test checked 13
transition paths on each layout, 30 software and Direct3D comparisons and
75 GPU selection frames. Mean absolute RGB error for the return frame
was 0.56 between the two renderers. These are project images. Focus loss,
online lobby returns and live retail rendering still need comparison.

## Saved tutorial paths

The [lesson table](lesson-coverage.md) lists every menu entry. The
[keyboard test](../tests/lesson_objectives.inc) drives the game through
held and released keys, checks each named row and reloads the progress file.
It now identifies repeated rows using the whole list of move labels.
That changes Tutorial 12 from 10 to 11 counted steps with no timing change.

| Tutorial | Credited steps | Completion tick |
| --- | ---: | ---: |
| 13 · Advanced Chains | 13 | 1,156 |
| 14 · Canceling into Special Attacks | 12 | 2,355 |
| 15 · Air Chains | 24 | 1,906 |
| 17 · Advanced Techniques | 16 | 1,905 |
| 18 · Canceling into Air-dashes | 6 | 306 |
| 19 · Blockbuster Sequels | 2 | 595 |
| 24 · Stunt Doubles | 4 | 992 |
| 26 · Double Snap | 3 | 4,358 |

- Cerebella's Merry Go-Rilla could not catch the grounded stagger from her
  standing medium punch. The correction checks the specific grab and
  stagger reaction. Blockstun, unrelated hitstun and airborne targets stay
  ineligible. Both the standalone stagger section and the final follow-up
  chain completed.
- Stunt Doubles uses the authored attack groups to track repeated openers
  for scripted point attacks in lessons. The first two chains kept Burst
  unavailable. Hit nine in stage five enabled it. Burst and the outgoing
  switch no longer also reported Idle. Both counters completed, including
  the one-bar switch, and the tracker cleared after the combo.
- Double Snap used to remove the active reserve before resolving the
  Outtake against it. The lesson now checks the second contact, including
  its zero-damage descriptor, before the handoff. An early attempt missed.
  Dropping the follow-up let the assist exit and the script reset. The
  successful route hit the landing hurtboxes until the script finished.

The scripted repeat and double-contact paths are bounded to lessons.
Projectile and tag history, the wider roster, off-corner behavior and live
network play need separate evidence. The scripted command `X+WP` in
Tutorial 22 exposed an unsupported token after a successful launcher.
Tutorial 23 contains the same command. Tutorial 20's airborne chain also
needs follow-up. These cases remain open.

## Challenge outcomes and a remaining timing difference

The encounter review (local file `build/polish-08/review/challenges.html`) covers 26
fights on each layout. A 180-tick keyboard pattern used the default solo
Filia choice when the roster was open. The simulation kept the normal
intro, clock, life, AI and end conditions. It drew each result screen
offscreen, held for 45 ticks, then returned to the original row with the
expected marker. Each run totaled 143,934 simulation ticks and 30,366 key
transitions. All four retained images matched across the two runs.

The CPU won 18 by KO and eight by timeout. These runs cover **losses only**.
Challenges 6, 8, 11, 12, 16, 17, 18 and 20 timed out. Low activity in 11
and 12 merits investigation. A move index alone cannot establish whether
a character was stuck or attacking.

In the sequential runs the only counter difference outside wall time was
the number of ticks with `active_normal >= 0` during Challenge 23. The
player and CPU counts were 641 and 3,726 on data02 and 642 and 3,722 on
data01. Both runs finished at tick 4,499 with matching remaining health.
Eight fresh-profile repeats of Challenge 23 then exposed a larger split.

| Data layout | Run 1 | Run 2 | Run 3 | Run 4 |
| --- | ---: | ---: | ---: | ---: |
| data01 | 4,737 | 4,691 | 4,737 | 4,691 |
| data02 | 4,691 | 4,737 | 4,737 | 4,737 |

Each repeat began with seed 1 and ended with a CPU win and 32,275 CPU
health. Both timings occurred on each layout. The source of the
46-tick difference remains open. Reproduce from
`build/polish-08/encounters` with
`runner.exe ../../../runtime/data02 fresh-directory 23 23`, using a fresh
directory for each invocation.

## Verification scope

The [receipt](checkpoints/polish-08.json) identifies the source snapshot,
release executable and local logs. The full Windows suite passed 183/183
with no skips. Ten additional checks passed on data01. Both layouts passed
private 1280×720 application launches, responded to three window messages
and exited cleanly. All 34 archive pairs and the supplied executable
retained their hashes.

The route checker compared all 129 Story and 26 Challenge starts against
the supplied executable. It started 44 tutorials and 72 trials on each
layout and completed 28 keyboard paths with 174 named steps, including
exactly the original 20 completion times. The separate Challenge run above
covers outcomes beyond these start checks. Native Linux, physical devices,
live multiplayer and complete mode acceptance remain open.
