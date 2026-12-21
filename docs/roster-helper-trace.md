# Helper capture playback

The W31 host (`b05a9b5a`) matched all 96 inputs in [Captures by spawned actors](roster-spawn-captures.md) across 20,368 ticks. All 5,120 held and release cursor samples matched. There were no rollback differences. From the repository root on Windows, run the following after generating the paired reports and their original reference cache.

```powershell
python -B tests/roster_spawn_captures_test.py --reports build/roster-full31 --build build/roster-w31
python -B tests/roster_helper_trace_test.py --binary build/roster-w31/filia-trace.exe --reports build/roster-full31 --out build/helper-trace.json
```

Use repeated `--character` options to restrict the replay, for example `--character fukua --character squigly`. The test requires each opponent, facing and player assignment once per input. It checks the original hit and life sequence, compares every tick of both players, and repeats the host replay from saved state. The separate cursor error count covers the held opponent's move, record, remaining time and sprite, including the release marker where the input reaches it.

## What changes the visible record

A child can hold the opponent while the summoning fighter is already free. The trace looks up the actual child owning the visible capture. It reads the one-based selector in slot `6F` and requires the opponent's displayed sprite to match that record of its own `Throw_Stun`. On unlink, the previous child's entity ID, a negative selector, and a pending reaction identify the final attached pose. Once the reaction has a record, the reaction owns the cursor.

## Contact and timing evidence

* **Fukua** uses the near edges of the push boxes for the distance test in slot `14`. The native path at `00498362` and `0049837A` calls `00497670` and writes the distance at `004983D5`. Against Filia, P1 facing right, the medium shadow reaches its attempt at tick 50 and captures at 54. The second hit at 80 reduces life to 14,750. The next record addresses the opponent's pause timer through the last-contact relation after the physical grab has ended.
* **Squigly** reaches geometric overlap with Filia at tick 41 in the same assignment. The first descriptor requires a reserve. The point becomes eligible on tick 42, when the selected descriptor permits response 3. Silver Chord then releases at tick 84. The mirror captures at 44 and releases at 88.
* **Umbrella** reads both viewport edges on entering Chomp. On the P1 right-facing back throw against Filia, native slot `0F` is 967 with point X 1471.5 before the tick 43 displacement. The left edge is farther than 500 units from the point, so Chomp adds no edge correction. At ground release the bubble spawns from the point's previous integer position, before the finishing record's displacement commits. Big Bubble retains the grab descriptor from Create into Captured. Wish Maker's second child increments slot `73` with zero damage. It produces the second hit at tick 182, with the opponent still at 15,500 life.

The original call at `00497A51` runs `004A1390` on the integer attachment coordinates. This function scales the offset from the carrier's integer origin by `A4` and `A5`, then truncates the resulting coordinates. Both bubbles use selector `72 = 0`, so there is no subsequent victim anchor subtraction. Contact occurs after ordinary movement. The pending step from that rescan joins the next tick's displacement at `0049C7B0`. Each actor adds that same displacement to its own world coordinates. Taking the difference of two rounded carrier positions loses precision.

## Umbrella release and retraction

The release script writes victim stop 3 on tick 76 for ground throws and tick 72 for air throws. The original scene visits the victim after the thrower in either player assignment. The [release adapter](../scripts/roster_release_stop.py) runs that frozen update, so the first visible stop is 2. Earlier saved references sampled the victim's input without this update. The bubble captures on tick 79 for ground throws and 75 for air throws. Its independent clock still expires at 178 or 198 where a trace reaches release.

The corrected W28 report matched all 32 Umbrella captures and all 16 Bite Grab inputs. For the left-facing P1 miss against Filia, the retracting tip samples the local offset before its movement is mirrored. At tick 86 its distance test reads 365, with final tip X 2001. It reads 350 at tick 87 and 335 at tick 88. Only the last value satisfies the strict less-than-350 condition, yielding recovery at tick 89.

## Other child and point checks

On Eliza's heavy Upper Khat, BloodMan's first immediate record selects the strength before applying any offset. Against Filia, P1 facing right, the original child enters move 2 at tick 17 with X 1974.5. Previously it also applied the light offset and reached X 2171, making a spurious contact on tick 22. In Painwheel's Hatred Install the point selects the stop extension using the opponent's current move categories. With neither fighter holding a target, the grounded defender receives stop 1 on tick 146. The focused candidate matched all three Upper Khat strengths, both Install meter cases and their rollback replays in 64 inputs and 15,008 ticks.

## Pending vertical displacement on ground trips

The original hit script stages its vertical displacement in slot `CB` at `004984B0`. The ordinary body update at `0058C828` precedes contact. The later attachment scan at `0058E750` through `0058E7A1` excludes the detached victim with slot `39 = 0`. On the next tick the actor is still frozen, but the live-body loop at `0058C810` through `0058C82D` calls `0049C7B0`. This consumes the pending movement and clears floor support.

| Paired input against Filia | Contact tick | Stop at contact | Pending CB | First moved tick | World Y before and after |
|---|---:|---:|---:|---:|---:|
| Annie P1 facing right, North Knuckle H | 43 | 9 | 120 | 44 | 64 → 184 |
| Big Band P2 facing left, c.HP | 24 | 40 | 40 | 25 | 64 → 104 |

Both measurements executed the original late attachment pass on the contact snapshot, then the ordinary movement pass on the next frozen snapshot. The stage floor is at 64. The earlier fixture dropped the request on the next animation update. W28 credited it on contact. The corrected reference preserves the impact pose and position through that tick, then commits the displacement once.

The isolated candidate matched all 32 freshly measured inputs across 5,544 ticks. These cover North Knuckle H on press and release, Big Band c.HP from close range, and the c.MP to c.HP cancel. The 48 previously matched controls cover North Knuckle L and M plus c.HP on block and whiff. They remained matched over 8,416 ticks. All 80 restored replays reproduced the uninterrupted host output.

## Black Dahlia barrel launch

The [movement-barrel regression](../tests/return_commands.inc) uses Dahlia against Filia at X 1400 and 2350 on a 3750-wide stage, with floor 64. The original replay used both player slots and facings for each mask below. After six neutral ticks and meter set to 500, the inputs are down at −2, down-forward at −1 and forward with the kick mask at 0, followed by neutral through 155. The comparison tracks the primary barrel spawned directly by Dahlia.

All 16 original streams entered move 228 on tick 0. Child 30 first appeared in move 1 on tick 11, at X 1550 facing right or 2200 facing left. Slot `AD` first contained the word `0x7fdbbbfa` on tick 52. The barrel entered move 8 and moved on that same tick, held the new position through tick 60 and resumed travel on tick 61. This supersedes the earlier tick-54 estimate from the local test.

| Kick mask | Initial speed | Speed at 52 | X at 52 right | X at 52 left | X at 155 right | X at 155 left | Move at 155 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 384 | 11 | 10.6000004 | 1560.59998 | 2189.39990 | 1695.79993 | 2054.19995 | 11 |
| 640 | 22 | 21.6000004 | 1571.59998 | 2178.39990 | 2144 | 1605.99963 | 5 |
| 768 | 29 | 29 | 1579 | 2171 | 2760.79980 | 989.198975 | 5 |
| 896 | 29 | 29 | 1579 | 2171 | 2760.79980 | 989.198975 | 5 |

The terminal speed was zero in each input. The paired x86 replays covered 2,624 ticks. The host diagnostic agreed on the barrel's move, record, X and local horizontal velocity for all 2,320 live samples after converting the printed coordinates to single precision.

## Persistent actor missing from Headsplosion

The 16 Headsplosion and minimum-meter cases first diverge at tick 100. The paired reference keeps Ms. Fortune in move 211. Its setup in `_RosterPoint.__init__` starts after `CreateHead` and recreates the bit-10 latch alone. The installed `CreateHead` variant also spawns child 0 with attachment 1. In the measured P1 right-facing Filia replay the native child manager contained only 45, 46, 48, 47 and their descendants 49 through 52 by tick 110.

FortuneHead move 59, records 2 through 4, decreases slot `AE` toward −225. Once that value is reached and owner slots `1B` and `48` are nonzero, the head sets owner bit 23 and copies its position to `A8` and `A9`. The point checks that bit for the link from 211 to 212. The host has a live head on move 59 and enters 212. The fixture provides no timing validation for the link until the persistent head is included. Keep those differences visible.
