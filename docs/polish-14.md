# Local check 14

The [verified application](checkpoints/polish-14.json) passed all 184
Windows tests and 16 additional data01 runs. I staged it at the Play
Latest shortcut and kept [check 13](polish-13.md) for rollback. Both
data layouts launched in disposable profiles at 1280 × 720. All 34
archives still matched Steam build 26588330. The original executable
comparison covers the starts of all 129 Story and 26 Challenge fights.

Both layouts started all 116 lessons and trials. The [keyboard runs](lesson-coverage.md)
saved 27 tutorials and seven trials across 287 steps. The previous 33
completion times were unchanged. The 15 offscreen rendering benchmarks
recorded 95th-percentile times from 1.67 to 6.37 ms. They exclude
display latency. Audio checks include 34 character banks in English and
Japanese, 252 selection sounds and 77 match and pause requests.

## Story and Arcade

When keyboard and pad confirmations arrived during one display update,
17 Story openings advanced by two lines. Thirteen of the skipped lines
have English and Japanese voice recordings. The other four have captions.
Fukua goes straight to a fight without an adjacent pair to test.

This also happened at the end of Story. A second device could skip
straight from the boss result to the credits. On all eight routes with
an epilogue it could dismiss the credits on entry, or skip the first
scene after them. At the end of Arcade, either pad's Start could pause
the credits before the first frame. Back dismissed them outright.

The new handoff consumes overlapping presses during those transitions.
The audio checks (local file `build/polish-13/narrative-audio/findings.md`)
verified one advance, the expected track and a working fresh press in
both data layouts. They use controller samples and an audio spy.
The 18 direct Arcade exits worked before and after the change.
Playback through speakers is separate.

## Complete Story fights

[play-story.py](../scripts/play-story.py) gives each route a separate
process, profile and input log. Run it with a new output directory and
a build containing [the Story test](../tests/story_roster_moves_test.cpp).

```powershell
python -B scripts/play-story.py --build build/roster-current-release --data runtime/data02 --out build/my-story-run --jobs 2
```

Use `--fighter filia` to select a single route. Add `--retry` to
withhold all inputs in the first attempt. The [player](../tests/story_playthrough.inc)
uses normal keyboard events. It reacts to facing, spacing and meter
without changing health or advancing a fight by hand. Start skips
dialogue. The credits run at normal speed and an epilogue must be
observed before Start can finish it. The test reloads the progress
record and rejects awards after a loss, repeated victories for one
encounter, missed credit pages and a failed return to the menu.

The final data01 (local file `build/polish-14/play/data01/summary.json`) and
data02 (local file `build/polish-14/play/data02/summary.json`) runs covered
all 18 routes with 127 KOs, two wins by timeout, 57 retries and
758,554 active input samples each. All 18 awards, 1,152 credits pages
and eight epilogues were present. Each pair of input and state logs
matched byte for byte. Dialogue timing and original full-fight
comparisons remain open.

## Saving and retrying

The profile checks (local file `build/polish-14/profiles/audit.md`) reproduced
three independent problems.

* Gallery previously lost all six old viewed entries after a failed
  read, two new views and a retry. Merging the marked bits on each
  page retained all eight entries. A later update from a stale catalog
  retained the changes from the previous session on the same page.
* With a Windows read lock during startup, changing the announcer after
  the file became available reset the saved gains, Spanish text,
  Japanese voices and legacy bindings. A session with unread settings
  now warns the player and keeps edits in memory while preserving the
  original file. After a successful reload, ordinary saves work again.
  A write failure after a successful read can still be retried.
* A synthetic 490-option Controls profile could expand beyond the
  512-row reader limit. A progress row with 40,000 backslashes exceeded
  its line limit after quoting. Both writers now validate a staged
  copy through the reader before replacing a readable save.

Three repeated storage failures during lesson, Challenge and replay
saves also recovered in the isolated tests. All four lesson and trial
IDs, four Challenge IDs and both replays persisted, avoiding reserved
and orphaned replay slots. Concurrent writers and power loss remain open.

## Eliza after a slide

During Challenge 23, a standing heavy kick on action 3,410 could still
be protected by the slide. Clearing the slide revealed a second issue.
The interrupted attack left a queued follow-up during hitstop. It
could activate on action 3,411 without a second press. Resetting the
age alone left the unwanted command intact.

The input probe (local file `build/polish-12/story-wins/age/evidence.json`)
now sees the first kick continue on the next tick. A later second press
still starts the follow-up. In the [recovery test](../tests/capture_moves_test.cpp),
holding the first kick, releasing it or tapping again after 2 or 17 ticks
does not start a second kick. Delays of 20 and 24 ticks start it at
tick 27. A delay of 26 starts it at tick 28. These times count from
the first recovery tick.

A seeded stale command also survived a roll into walking on both layouts.
The return to control now clears it for each move that bypasses normal
move entry. Both layouts failed before (local file `build/polish-14/roll-before/data02/capture.log`)
and passed after (local file `build/polish-14/roll-after/data02/capture.log`).

## CPU recovery

On each layout, 216 full CPU matches (local file `build/polish-14/cpu/comparison.json`)
took 1,622,150 updates and ended in 192 knockouts and 24 timeouts.
Each pair of traces matched. Eight differed from check 13.

In a private data01 build, a switch controlled whether an interrupted
command stayed queued after recovery. Keeping it (local file `build/polish-14/cpu/recovery/results.json`)
reproduced all eight check 13 traces byte for byte. Clearing it reproduced
all eight check 14 traces. The first pending command occurred on the
first changed tick (local file `build/polish-14/cpu/first-change.json`) in every
case. The probe counts from zero and the telemetry starts at one.
These are comparisons between local versions.

## Linux

The source audit (local file `build/polish-13/platform-audit/audit.md`) found
a one-tick difference at the first stage paint. The Linux host now
waits for a scheduled update before advancing the newly loaded stage.
The smoke test checks ticks zero and one. The pad reader now queries
the extended buttons exposed by its SDL2 headers. The grave accent and
equals key use the matching virtual key codes. Only the left mouse button
dismisses the title. The extended asset script includes the two Challenge
keyboard checks. Its shell syntax passed on Windows. Linux execution,
display timing and physical device checks remain open.

## Pause and retry audio

The sound requests (local file `build/polish-14/audio/findings.md`) show the
same pause surviving a return to character select in Arcade, Survival
and Challenge 7. It played once on the roster and once during loading.
Challenge 19 has fixed teams and repeated it only during loading.
Clearing the old pause before leaving the fight took the seven extra
requests per layout to zero. A focus change alone did not repeat it.

Fourteen pairs of natural losses also tested retry. Confirming from the
keyboard while a controller sent Start paused the new entrance. A second
confirm skipped it and requested both MatchIntro and MatchStart at once.
After the fix the entrance starts normally. A new Start press pauses
and a new confirmation can still skip the introduction. Survival already
loaded through the safe path. The Give Up prompt needs its own test.

## Challenge 22

Annie's team could earn an unintended win against the enhanced Eliza.
Sekhmet's contact script (local file `build/polish-14/challenge-play/eliza/evidence.json`)
read the unmodified maximum of 14,300 when healing from a hit. In one
retry her health dropped from 41,294 to 14,300 on action 350, although
she was the attacker. Her opponent won. Supplying the active encounter
maximum instead left her at 41,295 after that tick and her opponent
lost. The earlier [blood collection fix](polish-13.md#challenges) covers
a different script. Six contact checks include the disabled healing bit,
a 100-point heal, the 42,900 cap and other health multipliers.

## Filia's special moves

The [keyboard sequence](../tests/lesson_objectives.inc) for Tutorial 27
covers three strengths each of Hairball, Airball, Ringlet Spike and
Updo. It also uses two punches after the last Airball hit to cancel
into an air dash. The initial data02 input log (local file `build/polish-14/specials/data02/27-tenth/trace.log`)
records the second Ringlet Psych, both Gregor Samson hits, Fenrir Drive
and Tricobezoar. The first Gregor changes sides. The air input must
reverse direction. The saved result arrived at frame 4,645.

## Separate visual candidate

A dialogue comparison (local file `build/polish-14/symbols2/review.html`) shows
all 18 of Hungern's lines in Umbrella's Story. A first change moved
seven of the 13 named symbols to the correct font page. This affected
12 lines. The renderer still sampled a 512 × 512 rectangle grid as
pixels from 768 × 768 textures, cutting letters and button icons out
of unrelated cells. The second change scales the source rectangles
and uses the stored advance for each symbol. The two layouts produced
identical frames (local file `build/polish-14/symbols2/visual.json`) for all 18
lines, with 28 visible symbol placements per layout.

These frames come from a separate Windows renderer. The fixture advances
encounters to inspect dialogue. Full Story inputs are covered separately.
The verified desktop build does not yet contain this visual change.
