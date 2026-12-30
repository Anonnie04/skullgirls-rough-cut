# Local check 18

**Held back from Play Latest.** The Fukua team test found a stranded
victim. Keep [check 17](polish-17.md) available while the next build runs.
The application under test has SHA-256
`002d80f63c21f8cb06055c403bf16c2f0dc7ef9dc5e8977251757c6416e5f635`.

## Umbrella and repeated sound

On check 17, a capture left Umbrella's Hunger gauge reading from the active
reaction and writing the new value only to the suspended fighter. Each
update could announce the same change in level. Entry could also start a
second gauge for a team member returning to the fight.

The isolated replay (local file `build/polish-17/hungerTest/receipt.json`) recorded
**85 requests across 84 updates** from 7,219 through 7,302. Publishing the
change to the current fighter cut that to two. Keeping one gauge per team
slot reduced it to one. Tests allow another sound on a later genuine change
and repeat the transition after restoring a snapshot. The two Boss Marie
regression fights (local file `build/polish-18/sounds/verified.json`) matched all
input, state and sound-request logs from check 17.

## Why the release stopped

The expanded roster run tests all 18 fighters in both starting positions
and at six difficulties. In the Fukua team match at difficulty 4, position
0, two Umbrellas were on screen. The tongue connected during a later
Bite Grab while the point was still using a controller left over from a
standing heavy kick. On the next update that controller copied its old
release state over the new grab. The victim stayed marked as grabbed
without an attacker.

The test stopped at update 2,644. The frame log (local file `build/polish-18/cpu/data01/telemetry/fukua-4-0.csv`)
numbers rows from zero and ends one update before that failure. The
isolated correction (local file `build/polish-18/bite/bite.patch`) retires the
released throw on contact. With the correction, the tongue hands off to
the successful bite at row 2,642. An interrupt lands at row 2,643 and the
victim releases at row 2,644. Both layouts finish by knockout at update
8,575. Disabling just this correction reproduces the failure on each.

## Screens and controls

- The width checks (local file `build/polish-16/screen-review/receipts.json`)
  reproduced 74 clipped labels across 15 strings. The candidate fit all
  2,737 sampled settings rows per layout across seven languages and five
  sizes, from 640×360 to 1920×1080. The alternate Cairo test ran under
  MinGW on Windows.
- The translation review (local file `build/polish-17/aliases/findings.json`)
  matched submenu labels to the installed setting names and restored
  the Voice Settings heading. Reviewed the French voice screen and
  Japanese Single Player list. The footer about installed voices and
  the exit question still use English. No matching sentence was found
  in the supplied language tables.
- In two-client tests (local file `build/polish-16/peer-review/verified.json`),
  keyboard and pad confirmation together issued one Ready request.
  Cancelling an assist left the unconfirmed selection out of the promoted
  queue entry. The confirmed recordings matched across the two clients.
  Playback checks covered 32 points. One final checksum upload was missing
  when a client disconnected immediately. This used loopback.
- A Challenge 8 replay (local file `build/polish-17/boss-play/tag-guard-verified.json`)
  caught an incoming Squigly stuck in pushblock for 2,465 updates after
  the player stopped pressing buttons. Releasing the tag-in animation
  when the block takes over lets all 25 updates of blockstun expire.

## Playthroughs

The [receipt](checkpoints/polish-18.json) records 184 passing Windows
tests, 24 additional checks, and one failure in 216 full CPU matches.
Repeating the roster run with a sound observer produced the same results.
Each layout logged 220,332 requests, including 63,969 voice requests.
The long sequence of repeated Hunger sounds no longer occurred.

The nine additional Challenge runs (local file `build/polish-18/additional-victories.json`)
used the ordinary keyboard path with fresh profiles on both layouts.
The tests replayed the same keys in a second process and reloaded progress
in a new one. Input searches for 8, 10, 13, 17 and 20 tried different sequences
from saved test states. Only uninterrupted runs from the selector count as
wins. Challenge 8 finished with 6,359 HP and Challenge 10 with 85 HP.

The previous solution to Challenge 20 lost after the tag-in change.
The first different row showed the opponent counting down blockstun.
A new Peacock run won with 2,193 HP. The two layouts agreed on all 123
attempts, with 35 wins across all 26 Challenges and 737,222 total updates.

A separate private build tested a shorter [input plan](../tests/challenge_inputs.json).
The [runner](../scripts/play-challenges.py) earned all 26 clear markers
in 66 attempts across 19 fresh profiles per layout. It verified 28 wins
and 356,029 updates, with matching traces and saved results after restart.
The 66 attempts overlap the longer run. Do not add the two totals.

In the isolated comparison (local file `build/polish-18/story-review/review.json`),
five Story routes changed from check 17. Switching off all three gameplay
changes restored all five old traces. In separate runs, disabling just
Eliza's servant recovery restored Fukua, Black Dahlia and Robo-Fortune.
Disabling the tag correction restored Marie. Disabling the Hunger changes
restored Umbrella. The first changed rows (local file `build/polish-18/play/first-change.json`)
preserve the input and state immediately before each difference.

The Story routes (local file `build/polish-18/play/data02/summary.json`) reached all
129 wins, including two timeouts, with 50 retries, 722,250 input ticks,
1,152 credits pages and eight epilogues on each layout. Scripted inputs
skip dialogue with Start. Both layouts also checked 3,707 lines in each of
seven languages. All 196 sample images per layout matched check 17.
The existing seven differences between layouts are still confined to a
Filia background.

These checks exercise this project's simulation. The comparisons with
the installed executable cover encounter starts. Full timing, visual
and audio agreement with Steam and native Linux remain open.
