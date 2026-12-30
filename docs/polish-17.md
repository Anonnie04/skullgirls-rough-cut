# Local check 17

[Play Latest](../START%20HERE.md) uses this build. The [receipt](checkpoints/polish-17.json)
covers 184 Windows tests and 22 additional checks on data01. The checks
used private profiles on both installed layouts and kept the previous
executable for rollback.

All 129 Story and 26 Challenge starts matched the existing reference
checks. All 116 lessons opened. The [keyboard runs](lesson-coverage.md)
saved 34 tutorials and 18 trials across 499 steps. Painwheel, Valentine
and Squigly account for 81 new steps. Squigly’s successful scripted grab
now reports its contact at the next lesson update. Combat counters stay
with the new move. The previous 49 lesson paths kept their completion
times and step counts.

The Challenge checks included 124 attempts per layout, 30 wins and 21
distinct clears. Challenges 8, 10, 13, 16 and 17 still need wins.

## Repeated boss voice

In Challenge 25, leave the controls idle through the first loss. On
rematch, walk forward and tap Light Punch every fifth update. In the
recorded run one hit at update 12,368 requested the same hurt sound
170 times over 16 updates. Ten or eleven requests could run in one update.
A separate muted XAudio2 probe confirmed that 11 requests started 22
simultaneous speech layers. A single request started the intended two.

The host started the reaction on contact but also sent remaining stun as
the new-hit flag. The script then immediately re-entered the reaction.
The host now consumes the hit once and reports remaining stun separately.
The paired probe (local file `build/polish-16/bossreg/receipt.json`) kept the
original first loss and changed only the rematch. Inputs were identical,
and the state traces agreed through update 12,367. The corrected run
requested the cue once on 12,368. A second hit during stun can still
start its own reaction on either side.

With the fix active from the first fight, the idle loss changed from
4,020 to 3,942 updates and from 5,878 requests to 46 on distinct updates.
The subsequent rematch then had a different seed. That comparison cannot
isolate the sound change. The tests use the supplied banks, a request log
and a separate muted output test. The sound on physical speakers remains
unchecked.

## New Challenge wins

The additional keyboard checks (local file `build/polish-17/additional-victories.json`)
ran on both layouts. The recorded keys and state logs agreed on each
pair. A fresh process read the saved clears on each layout.

| Challenge | Result | Updates including entry and result |
| ---: | --- | ---: |
| 12 | Beowulf defeated all three opponents with all 2,860 HP | 9,788 |
| 25 | Boss Marie won with 4,850 HP and 166 timer ticks left | 12,660 |
| 26 | Eliza won twice across eight attempts | 69,797 |

In Challenge 25, waiting 1,600 playable updates let the boss enter the
next phase before walking forward and tapping Heavy Punch once every
ten updates. This is a different path from the single-hit audio test.
The old Challenge 26 rematch no longer won, so the extra tests include
a fresh launch and the seven following rematches.

## Full routes

Both layouts agreed on all 129 wins across 18 Story routes. Each run
included 60 losses, two wins by timeout, 735,491 keyboard updates,
1,152 credit pages and eight epilogues. In the 16 changed routes the
first differences (local file `build/polish-17/play/first-change.json`) all
occurred in boss encounters. The remaining two matched check 16
throughout. The 392 sampled dialogue frames agreed with check 16.

All 216 CPU matches agreed between layouts and with check 16. This
includes the state logs, 191 knockouts, 25 timeouts and 1,627,981
updates per layout. The results compare two versions of this project.

## Gallery, Replay Theater and Controls

A tap could begin and end between input polls. Gallery and Replay (local file `build/polish-16/menu-edges/findings.md`)
now read released taps through the configured bindings. An old Escape
does not close BGM Select after focus returns. Two consecutive taps
restart playback twice. Two players holding accept together give one
restart. The probe counts requests with a test audio output.

In Controls (local file `build/polish-16/menu-edges/capture/findings.md`), both
players saved a Light Punch change with a brief tap. The next Down
moved the selection. After reloading the settings, the original binding
stopped working and the new one worked. Cancelling Config All retained
the previous file.

## Training

Recording and playback (local file `build/polish-16/training-review/findings.md`)
stop when changing slots. The loaded takes stay available. A switch to
reversal playback waits for a reversal. Switching back releases the wait.
Losing focus during an active take pauses the session. Entering, leaving
or resetting from pause consumes the rest of that poll. These are local
choices to protect recordings. The input checks use synthetic controllers.

## Progress recovery

A temporary write failure could outlast a mode. Pending awards now retry
when changing modes or exiting normally. Failed stores retain their
pending changes separately. Recovery checks (local file `build/polish-16/progress-review/findings.md`)
used a blocked save path, restored the destination and reloaded the files
in separate processes. The accelerated Story and Challenge results and
synthetic lesson entry test persistence. They do not establish recovery
from a forced exit with a blocked drive.

## Sound across the roster

A separate bank probe (local file `build/polish-17/cpuvoice/results.json`)
checked 220,273 requests in 216 CPU matches per layout, excluding
rollback repeats. The frame, actor, bank, event and layer counts matched.
Nine Parasoul requests had two choices on data01 and three on data02.
The probe uses the first available choice and does not play to speakers.

One Umbrella manager sent 84 requests on consecutive updates after
capture, then another manager made a second request on the last update.
This issue remains in check 17. Six consecutive block voices in the
Cerebella case corresponded to six separate hits. The 100-update
playable Marie event has no audio sample. The separate Double head
effects forward to an owner cue. Those counts alone do not establish
that a sound should be suppressed.

## Platform input

Twelve punctuation keys previously became commands or unnamed bindings
in the SDL adapter. The adapter run (local file `build/polish-15/linux-review/findings.md`)
used MSYS2 on Windows. The Linux test script now includes the Story
dialogue check. Native Linux execution is still open.
