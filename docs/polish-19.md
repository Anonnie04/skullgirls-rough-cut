# Local check 19

The [Challenge results](challenge-coverage.md) and [lesson table](lesson-coverage.md)
separate individual wins from wider feature acceptance. All work uses private
profiles. The Steam installation and personal save files stay untouched.

## What changed since the playable Check 17 build

- Umbrella's sustained hunger state requests its cue once. The reproduction
  on [candidate 18](polish-18.md) had previously made 85 requests across
  84 updates. Tagging no longer leaves a teammate in pushblock for thousands
  of updates.
- A failed capture in candidate 18 held up that release. An older throw
  could overwrite the captured player's state after Umbrella's Bite Grab
  connected. Retiring the old sequence at the handoff restores the match.
  The difficulty 4 Fukua team fixture and a mirrored grab now exercise this
  path in the [CPU test](../tests/cpu_roster_test.cpp).
- Beowulf's chairless standing and jumping Heavy Punch now enter Grab Mode
  on the tested contacts. Knee and headbutt sequences accept fresh input.
  Squigly's Opera after a throw and Eliza's servants after a combo also
  have corrections in this build.
- A Gallery command arriving on keyboard and controller together advances
  one image. A skipped image stays unviewed after restarting. The Gallery
  sweep covered 930 image records, 147 pages and 88 sound entries.
- The settings rows fit the measured translations. Lobby confirmation and
  assist selection have updated guards. Only test clients use the earlier
  raw-frame protocol. The game still has packet and lobby connections.

## Recorded play

All 18 Story routes finished on both layouts. Each set produced 129 wins,
50 losses, two timeout victories, 1,152 credit pages and eight epilogues.
The inputs and traces matched the preceding candidate. The separate Marie
300% Extras run lost 14 times before a win with 2,460 health remaining.
The loss path retained no premature clear. The win saved 38 awards, played
64 credits pages and returned to Extras.

The revised Challenge run cleared 26 badges in 54 attempts. Challenge 15
has an independent profile after the old route missed it. Challenge 9 still
follows 19. The two layouts agreed across 362,820 updates.

Each 216-match CPU run covered 1,607,201 updates. There were 197 knockouts
and 19 timeouts. Match traces agreed between the two layouts. Compared with
Check 17, 97 traces changed. These are comparisons within the project.
Only the specified Story and Challenge opening fields were compared with
the supplied original executable.

## Remaining checks

- All 116 lessons started. Full keyboard runs still need to clear each
  remaining lesson and trial.
- The 32-stage sweep matched on both layouts in 130 pairs of frames. The
  black wedges on New Meridian's street show up on both layouts. The
  correction is in the next batch.
- The Marie audio reproduction matched its earlier cue and input traces.
  An extra CPU run with audio monitoring was interrupted during the break.
  This report excludes that run. Hardware listening remains open.
- The lobby checks are local. Real network conditions, native Linux and
  physical controllers remain outside this Windows check.
