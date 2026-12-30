# Saved results, lesson timing and menu audio

These checks used the Windows release build, isolated save directories and
the two supplied data layouts. [The checklist](../COMPLETION_CHECKLIST.md)
tracks broad acceptance separately.

## Results outside combat

| Flow | Failure reproduced | Verification |
| --- | --- | --- |
| Challenges | A temporarily unavailable file lost a win when leaving results. | Blocked the path during Challenge 7, won by timeout, removed the obstruction and returned to the selector. The clear appeared, reopened correctly and occupied one record. |
| Challenge music | Challenge 8 requested character selection music on the way to a fixed encounter. | Probed all 26 launches. Player-selected teams request the selection track. Fixed teams go straight to the stage. All request the stage track once and one menu track on return. |
| Controls | Opening the editor discarded the load error. Accept overwrote an incomplete or newer profile with fallback bindings. | Back preserves the file. On explicit Accept, the editor saves a byte-for-byte backup in the same directory before replacement. The test also reads Windows line endings. |
| Replay Theater | Returning to round 3 after filling an earlier slot selected round 2. | The browser retains the selected round and preview when a pending save changes its list position. Replayed 12,635 frames on each layout. |
| Online loading | A ready worker could start a canceled match. An agreement for the next match could be lost while the worker drained. | Tested Escape during loading, load cancellation, replacement agreements and transport recovery in local fixtures. |
| Story | Opening scenes could be queued while entering Arcade credits. | A separate script traversal recorded 205 scenes, 3,707 dialogue callbacks, 388 music cues and 367 effects on each layout. It advanced through 129 fights manually. The Arcade issue affected all 18 characters and is tracked separately from this build. |

Host audio probes count requests before playback. They cannot establish what
a given speaker or headset produces. The online tests use local peers or
controlled packet delivery.

## Timing and inputs

The same commands in Blocking gave two different traces in six independent
processes. The first jab could start on tick 63 or 64. The one-tick difference
accumulated across all five objectives. The lesson script used table handles
as keys and walked them in hash order. The runtime now visits the lesson
callbacks in registration order. A canceled callback is skipped immediately
and a newly registered one begins on the next tick. Normal CPU scripts retain
their previous dispatcher. All six repeats finished on tick 775 with
byte-identical traces. This establishes repeatability for these inputs.

During a lesson an attack restriction could also swallow a throw break, a
pushblock or a directional recovery. Each defensive input now reaches just
its own handler. Pushblock no longer presents a new blockstun event on each
tick. Team and reserve commands observe the current actor's restrictions.
Scripted opponents measure the signed gap between body edges. The defensive
and assist tests check which actor got credit, including a one-bar Stunt
Double. The assisted check covers one section of that lesson.

The [keyboard test](../tests/lesson_objectives.inc) now includes the
[twelve prior paths](polish-04.md#playthroughs) and these eight additional
saved completions. Each run enters through the game, applies presses and
releases, and reloads the saved IDs from the test profile.

| Added path | Named steps | What changed or was verified |
| --- | ---: | --- |
| Hit Confirmation | 3 | Repeated hits and guards across successive chains |
| Mixup Offense | 3 | High and low attacks against changing guards |
| Throwing | 5 | Throw breaks timed against observed startup |
| Putting It Together | 10 | Three successive sections with replaced objective lists |
| Defensive Techniques | 3 | Three separate pushes and three ground recoveries in each direction |
| Valentine trial 1 | 7 | Ground chain into the finishing super |
| Annie trial 1 | 5 | Special follow-ups into a super |
| Big Band trial 1 | 4 | A-Train catches the airborne target during hitstun |

Big Band's strike had previously inherited a veto intended for normal grabs.
The regression exercises both facings, ordinary air-throw rejection, capture,
damage, release and recovery. Twenty routes cover 93 named steps. The other
31 tutorials and 65 trials still need complete keyboard paths.

## Visual comparisons

The generated review at `build/polish-05/review/index.html` contains 26
captures. It includes the old and corrected blank tutorial transition. An
empty localization key used to display “players” while the screen wiped.

The 19 paired renders produced identical input and objective logs. Sixteen
pairs matched byte for byte with the unmodified data. Three captures differed
on Filia or Valentine. In disposable copies of data02, substituting matching
character definitions and art from data01, followed by the palette archive,
reproduced the Filia image. Substituting the UI assets also reproduced both
Valentine images. All 19 images then matched data01. The separate archive
experiment was removed after hashing. Both installed layouts stayed intact.

Open visual findings include the combo badge behind lesson instructions and
the bright background under footer text in Controls and Replay Theater.
The pictures compare project renders across data layouts. Frame-by-frame
comparison with a live original game, native Linux, physical controllers and
remote network play remain open.
