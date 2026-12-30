# Local check 16

[Play Latest](../START%20HERE.md) passed the 184 Windows tests and 22
additional checks on data01. The [receipt](checkpoints/polish-16.json)
records the executable, test logs and [previous build](polish-15.md).
The private profiles kept all runs separate from player saves.

## Combined results

On each data layout, all 129 Story and 26 Challenge starts agreed with
the reference checks. The 18 Story routes matched check 15 across 755,895
input ticks, 129 wins and 57 losses. The 196 dialogue samples per layout
also matched check 15, including the existing seven Filia differences
between layouts. All 216 CPU results held across 1,627,981 ticks. Nine
CPU traces changed only in the captured victim's stun field.

The Challenge runs (local file `build/polish-16/live16-challenges.json`) used a
separate instrumented keyboard build. Both layouts produced 26 wins
across 19 Challenges in 114 attempts and 672,224 updates. Of the 114
attempts, only the five Big Band restriction cases in Challenge 17
changed from the earlier probe. Challenges 8, 10, 12, 13, 16, 17 and 25
still need wins. Challenge 25 also exposed a burst of boss hurt sounds
that remains in this build.

All 116 lessons started on each layout. The [keyboard runs](lesson-coverage.md)
saved 31 tutorials and 18 trials across 418 steps. Two existing tutorials
changed duration. Punishing took 6,786 updates instead of 6,225 and
Throwing took 4,348 instead of 4,361. Reverting only the check for
forbidden commands during the movement rescan restored both previous
times on data02. The objective counts and progress reloads agreed.
These are comparisons to the previous project build. The exact timing
in the Steam game is still open.

## Pause and Help

The two devices can send a keyboard confirmation and a controller
button before the same update. In Training and local Versus, this could
select the first Help item before drawing the list. Entering Settings
could mute the game and save zero to disk. Returning after losing
focus sometimes moved the selected item back to the top.

The device checks (local file `build/polish-15/pause/findings.md`) cover 120
states on each layout. Per layout the fix prevented 32 accidental mutes,
eight unsolicited Controls saves and eight early How to Play dismissals.
All 16 paired Start inputs paused. Eight deliberate changes after opening
Settings still worked. The test simulates controller samples on both
sides. It does not check a physical device.

## Story retry

After a real Story defeat the old keys A and Z could still retry after
the player moved light punch and light kick to Q and W. The new keys
did nothing. P2 Start also retried P1's fight. If two devices confirmed,
the second input could skip the next entrance or pause it.

Seventeen states per layout (local file `build/polish-15/story-review/receipts.json`)
check remapped keys, a gamepad, conflicting player bindings, a draw,
pause Retry, exit to the menu and a deliberate second input. The fix
reads the first player's menu bindings at the result and consumes the
opening press once. The following fresh press can still pause or skip.

## Replay Theater

Quick Match (local file `build/polish-15/replay-review/findings.md`) let one
player choose Filia twice in different colors. The game wrote the
recording, then rejected the second fighter on playback. Local recordings
with per-slot data now accept this team. Repeated colors for the same
fighter and duplicate fighters without the local recording data are
still rejected.

After the correction the playback and live simulation matched on all
3,961 frames and requested the same four announcements. Five mapped
keyboard taps released between polls now work in the browser or during
playback. A damaged recording no longer sends extra audio requests.
The backend can suppress a repeated menu request, so this last test
does not show whether a listener would have heard it.

## Gallery failures

When a movie was unavailable the Gallery stopped accepting input before
a movie existed. The game had an error to display and no active screen
to show it on. The fix waits until the movie is ready and marks the
movie viewed only after that point. If the first shot fails to load,
the incomplete Story playback is discarded.

The archive tests (local file `build/polish-15/gallery/receipts.json`) used a missing
directory for the opening and the return, plus a separate directory
containing only the script and UI archives to fail on the first shot.
The error screen (local file `build/polish-15/gallery/candidate-data02/gallery-preview/movie-error.png`)
was identical in the six cases. Escape returned to Extras, started
menu music once and allowed reopening the Gallery. No original files
were moved. The private test also loaded all 930 full-size pictures,
147 thumbnail pages and checked 88 audio assets in each layout.

## Cancelling online play

The lobby test (local file `build/polish-15/loading-review/receipts.json`)
used the game's loading worker and an in-memory lobby. Cancellation
after loading had been acknowledged could start a match if the start
message was already queued. During play, Escape and controller Select
could request an exit twice. After cancelling as a spectator, the
second confirmation could reopen the connection screen.

The candidate sends one request for a player, waits for the server's
stop when the match is running and leaves the spectator on the menu.
The 12 states per layout used no live server or external connection.

## Tutorials and restrictions

Four Specials tutorials (local file `build/polish-14/trial-play/specials/audit.md`)
credited 78 steps in 21,496 updates per layout. Cerebella's capture now
reports strike stun while the target's usual clock is suspended. The
Peacock path uses the existing moves. Parasoul can charge down and
release Up for a special without allowing a prohibited jump. For
Ms. Fortune, the script can observe the incoming damage before the head
modifier reduces health loss. The one-update timing is inferred from
the supplied code and tutorial conditions.

A separate Big Band test (local file `build/polish-14/trial-play/reactions/summary.json`)
found that commands during recovery could use the wrong move restrictions.
Each layout ran 288 cases. The fix prevented 80 prohibited specials and
kept changes made while the character was in hitstun. All 144
unrestricted comparisons and 96 ordinary-button checks agreed.

## Win32 memory

A previous 32-bit executable ran out of space for a menu texture after
the boss phases. The 32-bit build of check 15 passed the same controlled
Arcade and Survival route but peaked at 3.74 GiB of process commit.
The change retains the original compressed sprite layers and expands
them for the bitmap cache. Each layer is still validated on load.
The 64-bit game keeps the existing expanded storage.

Both 32-bit runs now peaked at 1.40 GiB. The image comparison (local file `build/polish-15/x86/visual.json`)
records a single executable run both ways, the four screenshots from
each layout and a comparison to the 64-bit game. All 14 decoded sprite
checks agreed in the paired probe. The four final frames were different
between the old and new 32-bit versions. All four were closer to the
64-bit build after the change. The largest change was in the third boss
phase, where the mean absolute channel difference from x64 fell from
0.972 to 0.050 on a scale of 0 to 255. The exact source of the remaining
rendering differences is open.
