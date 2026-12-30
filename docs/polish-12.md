# Local check 12 · Input and spectator transitions

The [Windows receipt](checkpoints/polish-12.json) identifies the
executable staged at the desktop shortcut on 30 December 2026.
[Check 11](polish-11.md) remains available for rollback.

## Local Versus and Exit

Start local Versus with one fighter on each team. On the fighter grid,
both players press a button during the same update. The old controller
loop processed Player 1's choice, switched to Player 2 and then applied
the second button to a page that had never been displayed.

| Input in the same update | Before | After |
| --- | --- | --- |
| P1 confirms Filia, P2 presses Back | Removed Filia and played the callout and cancel cue | Kept Filia and played only the callout |
| P1 confirms Filia, P2 accepts | Skipped team size with an extra selection cue | Displayed P2 team size |
| Escape and P1 pad accept at the root menu | Requested quit | Displayed Exit |
| Keyboard selects Exit and P1 pad accepts | Requested quit | Displayed Exit |

The Windows and Linux hosts dispatch keyboard input before polling
controllers. The menu now remembers an ownership or Exit prompt change
until the host finishes the current input update. Both controller
mappers still read held buttons. Releasing and pressing again produces
one new action. The [Story test](../tests/story_moves_test.cpp) checks
the two Versus cases with a P1 keyboard and again with two controllers.
The two Exit cases intercept the quit decision before window destruction.

## Spectator replacement

The old cancellation test exercised an unfinished load. A replacement
can also arrive immediately after the previous match finishes loading,
or while a spectator catches up. In that case the host had switched
networking off while its offline practice view remained active. Audio
and opponent voice choices from the old match were still present.

The [network test](../tests/netplay_moves_test.cpp) delivers a stop and a
new match in one poll. It also delivers a plain rematch during spectator
play. Each direct transition retires the previous scene, stops combat
audio and clears opponent voices before the replacement loads. An
initial repair briefly requested the lobby track. The revised code
skips that request when passing directly between matches. Finishing the
next load starts one stage track, announces the intro once and sends
one acknowledgement. Returning to a visible lobby retains its music.

## Evidence

The independent before and after runs are in
`build/polish-11/menu-handoff/proof.json` and
`build/polish-11/spectator-followup/summary.json`. The latter includes
the intermediate music failure. Synthetic pad samples and in-memory
network packets keep these tests repeatable. They measure host audio
requests. Physical devices, live network timing and Linux event delivery
still need separate verification.

## Focused Windows runs

After integrating both changes, the following eight tests passed on
each data layout. The candidate opened at 1280 × 720 on each, responded
to three messages and closed cleanly.

| Windows check | What was exercised |
| --- | --- |
| Story | Six input handoffs, narrative, CPU encounter, retry and boss transition |
| Local Versus | Selection, palettes, tournament and results |
| Controller | Assignment, Controls, Help and persistence |
| Settings | Remaps, save recovery and 19 command lists |
| Gallery | Browsing, viewed state, music and movie return |
| Menu renderer | 75 GPU frames plus roster and palette coverage |
| Network | Loading and replacement, rollback and packet faults |
| Online replay | Spectators, save retry and abandoned rounds |

Each network run included two 1,000-frame comparisons. Both peers
converged after 23 and 16 rollbacks in the first comparison. The
second exercised lost, reordered and duplicated packets. The Story
test deliberately fails a settings write to an isolated directory.
The network test injects a late failure from a cancelled spectator
load. Both tests verified recovery.

## Screenshot review

Seven Gallery images, ten settings images and 12 of 14 Story images
matched across layouts. Gallery and settings also matched the 17
corresponding data01 captures from check 11.

Two independent render probes repeated the Story comparison. Matching
the return animation clock removed the differences in the Single
Player background, and the character selection nameplates also agreed
at a fixed time. The encounter with Parasoul retained 2,041 differing
pixels within x = 194–256 and y = 381–436. Both probes reproduced their
own layout's original encounter image exactly.

In a controlled run, rendering data02 with data01's decoded Filia
frames left all 2,041 differences. Substituting only Parasoul's decoded
frames and overlays removed every difference. Both probes retained
the active layout's combat data. The final game keeps each layout's
own artwork.

The focused receipt (local file `build/polish-12/focused-evidence.json`)
identifies the 16 runs and capture comparisons.

## Integrated Windows runs

All 184 Windows tests passed with zero skips. Eleven further tests
passed on data01. The menu benchmark measured 15 scenes on data02.
All 34 data archives still matched the supplied Steam installation.

Each layout passed 129 Story and 26 Challenge start comparisons and
loaded 116 lessons. The [keyboard paths](lesson-coverage.md) completed
259 steps in 24 tutorials and seven trials, including a saved result
and reload. Each layout's 216 CPU traces matched check 11 through
1,655,478 ticks with 184 knockouts and 32 timeouts.

Start comparisons do not exercise an entire route. Separate sustained
Story runs exposed a stuck recovery after a forward roll. The CPU
comparison measures changes across versions and can preserve an
existing error. The investigation continues in the
[local checklist](../COMPLETION_CHECKLIST.md#current-verification-pass).
