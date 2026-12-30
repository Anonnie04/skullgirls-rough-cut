# Local check 20

This batch adds seven Training settings, restores motion and reactions in
the scenery and fixes a missing counter that prevented a lesson finish.

## Training and tutorials

The Training menu and its in-match version now expose all 34 settings
from the supplied configurations. The newly connected controls are
Meter Setting, Drama, Ground Tech, Stagger Recovery, Skip Superflashes,
Escape Infinite Combos and Escape Delay. The focused checks cover both
facings, changing meter during a match, all 49 Drama choices, delays
during hitstop, and keeping these options out of Versus. The escape
tests start from known eligible states. Natural burst detection is
being tested separately.

Beowulf's follow-up during the Moonsault landing now spends Hype on the
tested input. Annie's Reflection Nebula can counter qualifying incoming
attacks during the taunt window. A late hit still deals ordinary damage.
The keyboard driver finished three more tutorials, saved progress and
reloaded the results.

| Tutorial | Steps | Updates |
| --- | ---: | ---: |
| 39 · Beowulf | 143 | 36,188 |
| 40 · Robo-Fortune | 53 | 15,189 |
| 41 · Annie | 46 | 14,425 |

The [full table](lesson-coverage.md) tracks individual results.
The current total is 39 tutorials and 18 trials across 814 steps.
The original 54 paths retained their frame counts.

## Stages

New Meridian's pavement now covers the reflection plane in both Direct3D
and software rendering. The hard black edges across the road are gone.
The loader uses the available skeletons for the background characters,
props, and opening sequences. World-space motion and changing texture
frames share an animation clock. A new shake waits for the previous
reaction on that particular object to finish. Saved match state contains
the individual start times, so drawing a frame twice cannot advance them.

The [scene tests](../tests/stage_scene_test.cpp) cover the street order,
different reaction lengths in the casino, and the Arena entrance,
shake priority, super flash and win animations. On both layouts the
geometry probe loaded 29 base scenes with 432 skinned objects. At least
219 moved in the sampled idle and opening frames.

A separate Windows probe rendered 226 images across 32 variants. The
same impact changed the image in 25 variants, and all 32 restored the
prior image when the event was removed. These frames were collected
before adding the Arena win and super-flash transitions. They establish
reproducibility within the project. Retail camera timing still needs
direct visual comparisons.

## Front end and local networking

- Short keyboard taps work on Controller Choice. A disconnected or replaced
  pad releases its unconfirmed side. Finalized choices remain intact.
- A simultaneous keyboard and controller press takes one action in the
  lesson catalog. A retry fits long instruction text again. The 72 trial
  labels use the supplied language tables. The private fit check measured
  315 title and completion labels per layout across seven languages.
- Escape and the Exit command share the original localized Yes/No prompt.
  The Japanese restart notice retains its final characters. The footer
  background changed to keep text readable.
- During a synchronization wait, both peers can submit the frame-120
  checksum on time. Six local paired matches produced 12 reports and
  matching replay files. These checks use local transports.

## Scope

The [receipt](checkpoints/polish-20.json) records the executable and
test evidence. The full Story, Challenge and extended CPU runs listed
in [check 19](polish-19.md) belong to that build. Hardware controller
testing, native Linux gameplay, and Internet matches remain open.
