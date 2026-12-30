# Lesson playthroughs and repeated sounds

This local Windows pass uses the supplied archives and the source in this
checkout. Steam build 26588330 remained read-only. The installed executable and
all 34 archive pairs retained their previous SHA-256 hashes.

## Playthroughs

The keyboard test enters each lesson through the selection handler, waits
for the supplied script, sends press and release events and checks the saved
IDs against the completed runs. It never sets a fighter's position, grants
credit or substitutes a script. It tracks named rows even when the script
replaces the entire list mid-lesson. Empty rows on text-only pages are
excluded. A fresh game session reopens the same isolated profile for
Punishing, whose opponent chooses attack strings using the shared random
stream.

| Tutorial or trial | Named rows | Observed behavior |
| --- | ---: | --- |
| Basic Movement | 2 | Avoided three items and jumped over three bombs. |
| Blocking | 5 | Back and down-back can block while walking is locked. |
| Basic Attacks | 3 | Standing, jumping and crouching hits earned separate credit. |
| Advanced Movement | 4 | Dash, air dash, double jump and super jump. |
| Advanced Attacks | 5 | Hairball, three Ringlet Spike strengths and a super. |
| Team Dynamics | 6 | Two tags, two assists and two snapbacks. |
| Defending Mixups | 3 | Switched guards through all three sets. |
| Punishing | 2 | Six timed attacks across two sets. |
| Filia trial 1 | 7 | Completed Hairball into Fenrir Drive. |
| Cerebella trial 1 | 6 | Connected the jump-in, Cerecopter and Diamond Dynamo. |
| Peacock trial 1 | 5 | Chained two light punches through BANG! into Argus Agony. |
| Squigly trial 1 | 5 | Completed both heavy punches, Arpeggio and Battle Opera. |

The [input sequences](../tests/lesson_objectives.inc) cover 53 named steps.
They exercise one successful route through each of these twelve scripts.
The other 36 tutorials and 68 trials still need completion checks. The
[route runner](../scripts/check-mode-routes.py) keeps start checks separate
from keyboard completion logs. To repeat only the keyboard tests on Windows
from this checkout, run the following command for each data directory.

```powershell
& .\build\roster-current-release\lesson-moves-test.exe .\runtime\data02 --objectives
```

## What the scripts exposed

- Team Dynamics waits for the actual assist exit taunt. Generic exit travel
  omitted it. The called reserve now owns the authored departure until it
  reaches its offscreen state. Its restrictions follow the fighter through
  changes in team order.
- After an air reaction in Punishing, the opponent could show a crouching
  jab while still reporting a falling move. The old run stalled after the
  first punish. The new run showed both crouching jab categories and
  completed the lesson.
- A one-bar limit in Robo-Fortune's lesson previously left five bars in the
  combat state. A held two-punch input incorrectly selected the stronger
  cannon. The resource and ownership tests use isolated callbacks in real
  encounters. They also check point and reserve life in Double Snaps.
  These probes do not count as completions.
- The game retries a failed save on lesson transitions. The result menu
  handles Next unfinished, Play again, Choose lesson and Give up, including
  remapped buttons, a held confirm and a full catalog. The test for blocked
  writes uses a temporary profile and preserves an unrelated progress entry.

## Presentation and sound

The objective list uses the supplied InGame scene, glyphs, instructions,
strike marks and scrolling limits. Explanations finish fading while the fight
is paused. A skipped intro no longer holds a white flash behind the text.
Live counter values replace the two formatting fields. The input history
hides when the script requests it. Training damage statistics stay out of
the objective list.

Isolated layout checks measured 542 explanation keys across seven languages
on both archive sets. All 7,588 measurements fit after reducing a small
number of overflowing labels. The two sets matched in 84 objective and
63 explanation preview pairs. These are project renderer comparisons.
The local review (local file `build/polish-04/review/index.html`) includes 45
captures, with the earlier failures and simulated screens identified.

Gallery music now restarts once when both players confirm in the same
frame. A later deliberate confirmation restarts it again. A lesson retry
keeps the stage music key and actual exit restores menu music. A cancelled
replay or online worker drains before it can start the stage or announcer
when cancellation has already reached the host. Successful online entry
uses the agreed seed and voice setup for its only intro. These checks count
audio requests with a test output device and simulated lobby traffic.

## Desktop verification

[Local check 04](checkpoints/polish-04.json) passed all 181 Windows tests
with no skips. The second data layout also passed the Gallery, replay menu,
networking and lesson tests. Both layouts matched 283 starting slots across
129 Story fights and 83 across 26 Challenges. Each of the 116 lesson
starts ran 120 ticks. Both keyboard runs saved the same twelve entries.
The Blocking result arrived on tick 775 on data01 and 770 on data02.
This timing discrepancy remains under investigation.

## Still open

The visual review caught a transient “players” label on a blank outro
during a wipe. Further checks cover the boundary between ordinary tags,
assist locks and Alpha Counters, plus cancellation arriving on the same
tick as loading completes. Full live networking, physical controller
testing, listening tests and native Linux verification remain open. The Linux
launcher dispatched the expanded checks under a mocked shell test.
