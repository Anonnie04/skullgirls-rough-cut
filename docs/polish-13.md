# Local check 13 · Story, Challenge, lessons and menu input

The [Windows build](checkpoints/polish-13.json) passed all 184 tests
with zero skips and eleven extra data01 checks. It is staged at the
desktop shortcut with a verified copy of [check 12](polish-12.md) for
rollback. Tests used isolated profiles. The Steam installation and
player profiles were left unchanged.

Each layout matched the supplied executable's 129 Story and 26
Challenge starts. All 116 lessons and trials loaded. The [keyboard
paths](lesson-coverage.md) matched on 33 saves and 268 named steps.
The two CPU runs matched for all 1,621,127 ticks apiece, including
192 knockouts and 24 timeouts. The slowest measured 95th percentile
across 15 offscreen scenes was 4.10 ms for the selection cursor.
Live display timing requires a separate check.

## Story progression and recovery

Marie starts her first encounter at node 2 as BossMarie. On the initial
run P1 won by knockout at combat tick 11,054. The win handler then tried
to find BossMarie in the list of 18 selectable characters. It threw
before moving to the next scene. The handler now resolves team names
only for a team award. The [Story test](../tests/story_moves_test.cpp)
checks a KO in this encounter after earning StoryFilia. The earlier
record survives without a premature StoryMarie award. Both Windows
layouts reproduced the exception and passed after the change.

Peacock's first Story opponent exposed a second failure. A trip at tick
17 led to a roll at 51 and WalkFwd at 90. Movement had resumed while
the hurt state still blocked control. A heavy kick two ticks later
produced an airborne attack on the floor. In one fight this state lasted
over 12,000 ticks until time expired.

The command that ends recovery may start walking, jumping, dashing,
throwing or attacking directly. The host now retains the first record
already consumed by that command. Tests also cover ordinary hitstun
and a roll following ground bounce. The [recovery test](../tests/capture_moves_test.cpp)
checks 13 inputs following each kind of roll in both directions, plus
walking and attacking after Big Band's ordinary hitstun. With neutral
input the remaining authored recovery must still run.

On the intermediate build with ordinary hit recovery, all 18 routes
completed on data02 in separate test profiles. The
trace inventory (local file `build/polish-13/first-story.json`) covers 129 wins,
including two by timeout, and 64 losses. Valentine needed a revised
opening input sequence. Every profile had a completion record, all
64 credit pages and a return from Story. These runs preceded the last
ground-bounce change.

## Challenges

In Challenge 23, Eliza's blood pickup could remove thousands of HP.
The spawned helper read the base health of 14,300 as its healing cap.
The encounter raises the owner's default to 21,450. The corrected
helper reads that slot's maximum. The [Eliza tests](../tests/eliza_moves_test.cpp)
include normal, enhanced and reduced health. Separate probes used
the supplied executable's encounter setup and healing expression.

For the same seed, entering Challenge 23 directly or after Challenges
1–22 produced 5,437 active ticks after the health fix. The entrances
differed by 52 ticks. In the sequential run the first pickup took
19,409 HP to 19,426 after three points of drain and twenty of healing.
See the comparison (local file `build/polish-12/challenge-timing/notes.md`).
This measurement predates the later hit recovery changes.

Run [the Challenge test](../tests/challenge_moves_test.cpp) with the
data directory followed by `--keyboard` to select three Filias through
the menu. The first path wins Challenge 5 by KO. The second guards
through the full clock in Challenge 7, then loses the rematch. The
test checks the badge, saved IDs and order of music and announcer
requests. It runs separately from the 26 encounter comparisons.

## Tutorials and trials

Tutorial 20 requires three escapes with ordinary attacks locked.
The locked attack input now reaches the defensive reaction if a Burst
is available. The command scan consumes the pending input before
the teaching script queues another. Landing checks use the support
value published on the previous scan. On both layouts the three taps
at 386, 818 and 1,473 started Bursts at 394, 821 and 1,480. The script
saved at 1,613. The comparison (local file `build/polish-12/lesson20/findings.md`)
details the earlier keyboard paths that changed duration. Mixup Defense
and Punishing use the opponent's position and move to time inputs.

Tutorial 25 requires a guard cancel into EKG Flatliner. The original
move-entry block at `0049CFBF` selects moves tagged `PBGCFlashOK`
while the guard-cancel timer is positive. It starts a 15-tick flash,
sets the timer to −5 and requests effect 401. The ordinary signed
countdown advances to −4 for the next script observation. The
44 entry checks (local file `build/polish-13/pbgc/native.json`) ran those
instructions with controlled category results and intercepted the
effect request. Both layouts passed the last valid input and rejected
the next tick in fresh profiles. The lesson can also request extra
hitpause. Both layouts recorded six ticks for an earlier pushblock.

The forcefield has two layers. At frame 768 the rear layer originally
snapped to the fighter's feet. Its emitting layer was 185 units higher.
Attached effects now follow the emitter. The [keyboard test](../tests/lesson_objectives.inc)
checks the two clocks, single effect births and the shared center.

Before (local file `build/polish-13/pbgc/data02/guard-770.png`) ·
After (local file `build/polish-13/anchored/data02/guard-770.png`)

## Scrolling objective list

In 140 checks of the supplied executable, an outgoing label faded
without changing the opacity of the completed strike. A fourth row
must appear beyond a three-row list while it shifts. The new
[render test](../tests/lesson_moves_test.cpp) samples a region past
the letters so that the text cannot mask the result. It checks both
directions and replacement with a list of the same size. All
30 controlled pairs (local file `build/polish-12/scroll/renders.json`) matched
across layouts. A long list in an ordinary playthrough still needs
review.

## Input and sound between menus

On both layouts, Escape during Credits plus a controller confirmation
in the same update closed Credits and opened it again. The audio host
received three music requests including the original entrance. The
second request restored the menu track and the third restarted Credits.
The repaired sequence ends at the menu track. Contributors had the
same behavior.

The [settings test](../tests/settings_moves_test.cpp) checks both
directions of this handoff. It also checks entry to Controls with a
held Start button and entry to Replay Theater with another key still
in the event queue. Lobby Play and Quick Match used an empty port.
The old handler tried to submit the form immediately. A new press
now triggers validation. The test asserts that no worker connects.
The input comparison (local file `build/polish-13/audio-audit/findings.md`)
uses keyboard events and simulated pads. Playback hardware, live
submission and Linux event delivery are separate checks.

## Extent of validation

The isolated evidence (local file `build/polish-13/evidence.json`) records the
source-specific checks and two early keyboard passes. The latter
completed 33 paths and 268 named objectives in 54,755 frames on each
layout. The Challenge keyboard cases passed again in the full build.
Both copies of the main program opened and responded to three window
messages at 1280 × 720 before closing.

## Paired route evidence

The two Story trace sets (local file `build/polish-12/story-wins/evidence.json`)
cover all 18 routes. The later comparison reran Big Band and Marie on
data02 with the ground-bounce fix. The other sixteen data02 traces
already matched the data01 run on the updated engine. The trace hashes
match for every route in the combined set.

| Outcome | data01 | data02 |
| --- | ---: | ---: |
| Wins by KO | 127 | 127 |
| Wins by timeout | 2 | 2 |
| Losses followed by a retry | 60 | 60 |
| Active frames | 787,314 | 787,314 |
| Persisted route awards | 18 | 18 |
| Credit pages | 1,152 | 1,152 |
| Epilogues followed by a return | 8 | 8 |

The playthrough guide (local file `build/polish-12/story-wins/README.md`)
describes the keyboard strategies and the builds used. It includes a
separate C++ runner tested on Filia and Eliza. The results measure
progression and game state. Dialogue tracks and input handoffs require
additional checks.

The Challenge traces (local file `build/polish-12/challenge-wins/summary.json`)
match across layouts for 32 fights and 234,724 ticks per layout on
the ground-bounce candidate. The paired profiles cleared Challenges
2, 3, 4, 5, 7, 14, 23 and 26. The other eighteen still need paired
victories. The notes (local file `build/polish-12/challenge-wins/notes.md`)
distinguish the subsequent slide probes and exploratory wins.

## Command timing and CPU matches

In a centered, flat-stage probe the original executable dispatched
Peacock's forward roll into 13 different outcomes in each facing.
All 26 matched the target move, visible record and remaining ticks in
[the recovery test](../tests/capture_moves_test.cpp). The original
counter includes the current tick. The host stores ticks remaining
after that tick. The entry logs (local file `build/polish-13/command/data02-roll.json`)
use the same convention for both results. The reference uses the
pinned data02 archive. The separate decoded comparison (local file `build/polish-13/command/dump-comparison.json`)
matched both characters' move tables and boxes to data01. No second
executable run is inferred from those matching tables.

The CPU review (local file `build/polish-13/cpu/audit.json`) compares the first
changed tick for each match against check 12. In 96 cases the fighter
left a roll into a grounded attack. In five the opponent scored a hit
on that tick. In one the fighter exited airborne hit recovery into a
throw. The remaining 114 matches retained their entire frame logs.
These comparisons identify the first visible effect of a code change.
They do not establish full-match equivalence to the original.

## Open cases after the combined build

In a separate probe Eliza's slide can still leave her protected
during the following attack. An isolated change clears that state
and keeps the first record of standing heavy kick. The
reference inputs (local file `build/polish-13/command/data02-keys.json`) also
show a second issue. On the original, a single tap after
Wakeup_Faceup_Recovery stays on the first kick. The test build can
start the follow-up on the next tick with no second press. Keep the
slide and command consumption tests separate from the verified
roll outcomes above.
