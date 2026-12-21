# First-pass point inventory and replay queue

This review keeps the 17 fighters in the requested order. Eligible opponents are each fighter's mirror and Filia. Every new family has eight rows, covering both opponents, tested player slots and physical directions. The actor is identified separately from the absolute P1/P2 frame masks. The baseline and supplement have disjoint IDs.

## Frozen input review

W41 used host `ddafb761d631fe74ffc187dcade0cdaf2cbdecd6ebbcb87e24642495134deb80`. All 19,544 original survey streams agreed through 3,074,736 frames. The comparator confirmed the requested action in 18,283. The remaining 1,225 action misses and 36 missing positive control grades had complete identical replays and stay in the notes. They supply no positive evidence for the requested action. A stopped original, a difference before a stop and a failed restoration all remain open.

The installed tables have 9,931 point moves, 204,592 input-reading links and 36,530 state-only links. The 1,005 child tables add 179 input-reading and 4,889 state-only links. Each ordered link remains individually addressable in the inventory. Several links can dispatch immediately to one visible move. Seeing the destination never proves the source, selected predicate, ordinal or window. Counts in this table refer to the original survey alone. “Targeted” counts distinct incoming input destinations named as a primary target, excluding the idle control. “Seen” counts distinct point moves displayed by the native trace, including states without an input link.

| Fighter | Moves | Input links | Destinations | Targeted | Seen | Baseline streams | Frames |
|---|---:|---:|---:|---:|---:|---:|---:|
| Parasoul | 568 | 13,943 | 150 | 58 | 125 | 1,360 | 215,880 |
| Peacock | 548 | 7,654 | 136 | 52 | 131 | 1,224 | 194,168 |
| Umbrella | 612 | 13,967 | 131 | 48 | 142 | 1,144 | 179,336 |
| Cerebella | 564 | 12,419 | 139 | 52 | 119 | 1,144 | 167,288 |
| Ms. Fortune | 545 | 10,354 | 138 | 52 | 113 | 1,056 | 153,816 |
| Painwheel | 578 | 8,885 | 135 | 48 | 129 | 1,080 | 173,144 |
| Valentine | 589 | 13,932 | 144 | 58 | 144 | 1,168 | 184,720 |
| Double | 565 | 8,609 | 126 | 52 | 115 | 1,080 | 168,264 |
| Squigly | 627 | 15,712 | 158 | 58 | 141 | 1,184 | 188,064 |
| Big Band | 578 | 12,142 | 132 | 51 | 137 | 1,072 | 169,016 |
| Fukua | 538 | 15,081 | 129 | 52 | 123 | 1,136 | 185,368 |
| Eliza | 645 | 11,298 | 168 | 52 | 143 | 1,112 | 170,688 |
| Beowulf | 688 | 11,916 | 167 | 48 | 132 | 1,040 | 154,008 |
| Robo-Fortune | 545 | 9,315 | 142 | 52 | 110 | 1,096 | 163,384 |
| Annie | 582 | 14,286 | 145 | 65 | 141 | 1,312 | 215,968 |
| Black Dahlia | 604 | 15,059 | 142 | 59 | 134 | 1,216 | 202,984 |
| Marie | 555 | 10,020 | 133 | 56 | 126 | 1,120 | 188,640 |

## Additional streams on W41

The supplemental 134 families exercise actual incoming links, including repeated normals, stance-specific PushBlock, kara throws, dash jumps, successive George summons and aerial follow-ups. The first sweep compared 173,032 of 183,824 frames. All 1,072 restored replays agreed with their forward host runs. The original reference stopped early on 48 Peacock rows after a discrepancy and on eight otherwise equal Eliza rows. The independent extensions below complete those 10,792 remaining frames. The original survey retains its exact inputs and grades.

The following snapshot precedes those extensions and any later host fixes. “Notes” are equal-frame misses. The two difference columns are disjoint. Every fighter had eight standing and eight crouching PushBlock differences. The specific open families are important because a new failure can expose another issue after the first mismatch is fixed.

| Fighter | Trials | Confirmed | Notes | PushBlock | Other differences | Stopped only | Other open families |
|---|---:|---:|---:|---:|---:|---:|---|
| Parasoul | 88 | 32 | 40 | 16 | 0 | 0 | — |
| Peacock | 96 | 32 | 0 | 16 | 48 | 0 | Six ordered George pairs |
| Umbrella | 56 | 8 | 8 | 16 | 24 | 0 | j.LK follow-up, s.MP branch, kara throw release |
| Cerebella | 72 | 32 | 8 | 16 | 16 | 0 | j.LP second and third |
| Ms. Fortune | 48 | 32 | 0 | 16 | 0 | 0 | — |
| Painwheel | 56 | 40 | 0 | 16 | 0 | 0 | — |
| Valentine | 72 | 40 | 16 | 16 | 0 | 0 | — |
| Double | 56 | 40 | 0 | 16 | 0 | 0 | — |
| Squigly | 56 | 40 | 0 | 16 | 0 | 0 | — |
| Big Band | 88 | 56 | 16 | 16 | 0 | 0 | — |
| Fukua | 56 | 40 | 0 | 16 | 0 | 0 | — |
| Eliza | 96 | 56 | 16 | 16 | 0 | 8 | c.MP second hit and spawned objects |
| Beowulf | 40 | 12 | 0 | 16 | 12 | 0 | Dash HP and mirror dash jump |
| Robo-Fortune | 48 | 32 | 0 | 16 | 0 | 0 | — |
| Annie | 64 | 48 | 0 | 16 | 0 | 0 | — |
| Black Dahlia | 40 | 16 | 0 | 16 | 8 | 0 | s.LP follow-up |
| Marie | 40 | 24 | 0 | 16 | 0 | 0 | — |
| **Total** | **1,072** | **580** | **104** | **272** | **108** | **8** | |

## Independent native extensions

On Peacock's six ordered George pairs the original point attack is already active when the later projectile contact scan begins. The native scene orders ordinary attacks by actor creation, then skips recipients already served. The extension defers children 28–30 until the older point has made a real contact attempt. It requires separated point geometry and a native miss. A shot can then hit, including the low George hitting Filia on tick 73 or 74. If the point geometry overlaps, the original limitation remains. All 48 old prefixes, totaling 3,440 frames, agree exactly. The extended traces cover 13,296 frames, with two hits each. W41 still diverges on the new normal selected when the second summon finishes. In the P1 right mirror L to M example, both actors enter 190 on tick 6 and 194 on tick 18. The original point enters 124 on tick 57. W41 briefly enters Stand and takes the following button press on tick 60.

Eliza move 139 issues two requests at the same record. Children 20 and 21 are sent in authored order through the paired object registry. All eight native prefixes, totaling 296 frames, are identical. The first contact on tick 15 leaves the recipient at 14,950 life and the second on tick 37 leaves 14,650. All 1,232 frames and the eight restored W41 runs agree. Together the extensions increase confirmed actions to 588 with 104 equal-frame notes. All 380 previously reported differences remain observable on W41.

## Later point checks

The W44 review in `build/roster-first44/review` used host `2b0615e408e456a2a085fbb69c32f63aba50b5d8babf224d80d98381bf9de965`. The point supplement in `build/roster-first44/point` agreed on all 1,072 inputs and 183,824 ticks, including reversed-order restoration. The strict ledger records 944 actions and 128 equal-frame notes. This leaves the earlier W41 open counts above as a historical snapshot. The independent W44 tag checks cover 136 streams and 4,624 ticks. The 312 sequel probes contain 296 full 21-tick sequences and 16 one-tick negative selector samples, totaling 6,232 observations.

The separate `corners.jsonl` repeats the positive standing heavy punch control from each fighter's central `s-hp.close` case. The actors start 95 units apart at X 185 and 90, or X 3,565 and 3,660. Only the horizontal starting position and identifier change. A W43 diagnostic found first-tick position differences in 132 of the 136 streams. The preceding body snapshots must survive the first facing and clamp pass. A scratch host retaining them matched all 136 corner and 136 central runs through 19,744 ticks per set with restoration. These observations cover one point attack at both boundaries.

## Reviewing the remaining command links

[`roster_command_review.py`](../scripts/roster_command_review.py) records incoming source indices, an example link and command shapes in `classified.jsonl`. The original queue keeps every link ordinal. Among 1,368 destinations without direct trials, 255 raw targets had appeared in the native traces, 284 had only an observed visible successor and 829 had neither. The table-based visibility heuristic identifies 800 potential immediate dispatches. It cannot establish which hidden branch ran. The following groups use source links and authored move names for triage, with no automatic passing grade.

| Context | Destinations | Context | Destinations |
|---|---:|---|---:|
| Recovery or burst | 306 | Movement | 299 |
| Team | 176 | Defense | 170 |
| Other follow-up | 119 | Kara or snap | 85 |
| Stance | 75 | Intro | 55 |
| Assist dispatcher | 38 | Air follow-up | 21 |
| Normal dispatcher | 18 | Other direct commands | 6 |

The last six destinations have Stand or Normals links outside those shared groups. The 48 supplemental trials represent every mirror and Filia assignment, slot and direction. All start with 500 meter and a gap of 95. Their IDs, reports and cached originals are separate from the 19,544 streams and 1,072 point checks.

[`roster_command_reference.py`](../scripts/roster_command_reference.py) samples the input history and calls original `004A3810` before the action scan. It initializes the previous direction at actor +343 to −1. The turn count at slot 23 reaches six on the two supers. Earlier point-only trials dispatched 173 or 152 at tick 9 and stopped on unsupported captures. On the new fixture every one of those 16 prefixes agrees through tick 8. All 32 remaining controls agree to the earlier end or stop, totaling 4,840 unchanged ticks across 48 controls. The adapter requires the actual `004A0F82` handoff, both native attachment pointers, the victim definition and a verified successor from the immediate scan. Cerebella child 7 starts while linked. Fukua child 0 inherits the last contact after release. Their requests run in the existing paired actor registry.

Fukua's authored success records 156 and 170 disable the stage floor while she moves down 38 units. The owner is already below the floor when she releases the opponent. The former unlinked point step implicitly forced collision on that tick's successor. The original movement call at `0049C7C6` reaches `0049C98D`, which reads slot A2 at actor +288 and branches to `0049CCE7` if zero. Passing this live value to the native step preserves Y = −38 through the masked interval. The ordinary, armored and super paths return to Y = 0 on ticks 109, 131 and 127 respectively.

| Command | Measured original observations, zero-based |
|---|---|
| Umbrella s.Taunt_Kara | This input took Cutie Ptooie 205 at 6, hit at 24 and never entered 254. |
| Cerebella s.GorillaThrow | 166 at 6 and Stand at 48 with no capture. |
| Cerebella s.SuperThrow | 218 at 9 and 219 at 54. Seven hits leave 10,700 life. Release is at 442 facing right or 446 facing left. |
| Fukua s.CmdThrow | 152 at 6, then 156 at 14. Four hits end at 102 with 13,800 life and release. |
| Fukua s.ArmoredCmdThrow | The dispatch to 155 is visible at 6. The same four-hit catch starts at 36 and releases at 124. |
| Fukua s.SuperThrow | 168 at 9, 170 at 70 and unlink at 95. Hits two and three occur at 172 and 176, ending at 12,500 life. |

W46 host `538ae495c2c755bc62b7fbc49705c53bcb9e67da24319d1b18624631ba72b9ab` completed 19,128 ticks with no restoration discrepancy. There were 36 real differences and 12 equal-frame notes. The four GorillaThrow mirrors caught an extended hurtbox despite the native miss against the defending body. The other 32 differences involved entry and playback of command throws. The four Filia GorillaThrow attempts and all eight Umbrella trials matched on their observed paths. They provide no evidence of a successful GorillaThrow or taunt.

The W47 report at `build/roster-first47/commands` uses host `c310408f30321b245930f8028d02af987b557a4913198ca45ac99004e7286a83`. All 19,128 ticks were compared with zero restoration mismatches. The eight Cerebella supers match and the eight GorillaThrow whiffs now agree. Counting the eight Umbrella notes gives 24 equal traces. The remaining 24 differences are Fukua's post-release contacts. In the ordinary catch, tick 104 writes 4 to the target's slot 34 at `0048C22B`, followed by decrements at `00499A9E`. The armored variant writes on tick 126. For the super, the victim is down at tick 170 but the pre-motion support flag is still zero. Child 0 enters Kaboom on tick 171. Child 1 activates on 172 and hits again on 176. W47 hits on 170 and 174.

In the P1 right-facing GorillaThrow mirror, pose 525 at X 1,469 covers 1,721–1,899. The foot of defending pose 13 at X 1,621 reaches 1,744 but the guarded body ends at 1,670. The original `0049E470` selects that body for descriptor byte +13 bit 2 or +19 bit 7. The installed point tables have no cases of the latter flag. W47 used this shared body selection in place of the Beowulf and Valentine move checks. The regression audit selected W44 rows by throw category, throw or tech intent, or any observed move containing one of these descriptors. All 1,448 inputs and native cache keys were unchanged across the 17 fighters. W47 matched 264,200 ticks with 1,400 confirmed outcomes and 48 equal-frame notes. These controls are a subset of the original survey.

The follow-up pilot in `build/agent-coverage/p16/cg/g4b-replay.jsonl` refreshed the live target for Fukua's 81:5B condition and 81:34 write. The explosion reads support before the stage clamp and its deferred child waits for the next update. On tick 172 the recipient is in OnFloor_Front_Impact_ForReal. It has Knockdown and DownFront, so the incoming sweep dispatches OTG_Hit_Front_Start before the usual sweep response. Horizontal speed has magnitude 9 and vertical speed is 15. Tick 176 then enters Hit_Tripped with 45 ticks of pause.

The raw W44 review found 276 contacts following a Knockdown tag in 80 survey rows. Hit_Tripped accounted for 260 and Tripped_Fall for 16. Neither carries a DownFront or DownBack orientation, so the new branch excludes them. No OTG entries occurred in those survey replays or the 1,072 follow-ups. The pilot matched all 48 commands, the 80 historical controls and 368 point checks for Fukua, Cerebella, Parasoul, Peacock and Umbrella. Across these 496 inputs and 113,520 ticks there were 400 confirmed actions, 96 equal-frame notes and no restoration differences. This pilot is separate from the integrated build results.

The integrated W48 host `c995b27cc8a0624233a5aea4cb82ddafee59fda8a1332b4d1599ebb0144632b0` matched all 48 commands in `build/roster-first48/commands`. This used the same native cache as W47, with adapter SHA-256 `d6956ea906de9cd39c2a81c60aa1d4a3ec213b59b9810157480115a6e13e073f`. All 19,128 ticks and restoration checks agree. The 32 confirmed throw paths are the eight Cerebella supers and all 24 Fukua captures. The 16 equal misses stay separate. The offline test passed with both `--require-match` and the optional older floor control.

~~~powershell
$work = "build/agent-coverage/p16"
python -B scripts/roster_command_review.py --review build/roster-first44/review --build build/roster-w46 --out "$work/commands"
python -B scripts/roster_point_extensions.py --build build/roster-w46 --cache "$work/reference" --out "$work/commands46" --cases "$work/commands/commands.jsonl" --jobs 1 --fast --batch 8
python -B scripts/roster_command_reference.py --build build/roster-w46 --cache "$work/reference" --out "$work/command-floor46" --cases "$work/commands/commands.jsonl" --jobs 1 --fast --batch 8
python -B tests/roster_command_review_test.py --generated "$work/commands" --review build/roster-first44/review --before "$work/commands46" --after "$work/command-floor46" --cache "$work/reference"
~~~

For a newer host, change the extended run's build and output folder, then pass that folder to `--after`. Add `--require-match` to reject any remaining gameplay differences. The default test checks exact streams, original controls and full native timing while retaining differing host grades.

If the earlier floor pilot is available, `--floor-control "$work/final-commands46"` checks its independent adapter hash and each old frame. Exactly 344 frames differ exclusively in Fukua's vertical location after release. No other field or character changes under this correction.

## Repeating the review

The first command generates deterministic inputs directly from installed tables. The second reproduces W41 under the integrated native runner. The additional runner accepts the same options and uses the two separate native fixtures. New traces are keyed separately, preserving unaffected cached originals and the prior comparator.

~~~powershell
$work = "build/agent-coverage/p16"
python -B scripts/roster_first_pass.py --build build/roster-w41 --out "$work/planned"
python -B scripts/roster_native.py --build build/roster-w41 --cases "$work/planned/targets.jsonl" --cache "$work/reference" --out "$work/point41" --jobs 1 --fast
python -B scripts/roster_point_extensions.py --build build/roster-w41 --cases "$work/planned/targets.jsonl" --cache "$work/reference" --out "$work/extended41" --jobs 1 --fast
python -B tests/roster_point_projectile_test.py --before "$work/point41" --after "$work/extended41" --cache "$work/reference" --include-eliza
python -B scripts/roster_first_pass.py --build build/roster-w41 --reports build/roster-full41 --supplement "$work/point41" --narrow build/roster-first41 --teams "$work/tag41" --out "$work/review41"
python -B tests/roster_first_pass_test.py
python -B tests/roster_first_pass_test.py --generated "$work/review41"
~~~

The frozen 1,072-stream targets have SHA-256 `5ac5110c1ce7b610312d8d68abdf5ea695ec287d347504773a9b6e5262f63443`. To work with a newer host, use corresponding build and report directories, preserving separate results for each. Pass `--native-extensions` when the supplemental runner includes the two added adapters. The inventory allows only the exact new module hashes for their respective fighters. The projectile audit independently checks every original prefix, action, damage and timing. Use `--require-match` for the extended gameplay gate on the fixed host. A historical discrepancy still causes the strict comparator to return a nonzero exit status.

The review writes an ordered inventory per fighter, combined and individual runnable inputs, a JSON summary and a persistent JSONL queue. A filtered supplemental report must be an exact subset of generated inputs in their original order. Every remaining row stays runnable. The original W41 queue has 388 point rechecks, 1,368 incoming destinations for manual review, and 220 requests for additional evidence. The 1,365 equal-frame action and control notes are kept separately. The queue distinguishes observations from work to do.

- `recheck` identifies an exact baseline or supplemental ID with its first difference, restoration defect or original stop.
- `run` identifies an unsubmitted supplemental input. Select it with the existing runner's ID filter.
- `inspect` records an incoming target, a source move and ordered link ordinal. Consult the per-fighter inventory for every variant and state-only link. Multiple hidden dispatchers, team-only actions and disabled abilities can share the same destination. No automatic pass or failure is assigned to unseen links.
- `evidence` records measurements that cannot be established by the submitted point-state reports. An explicit corner category is present only for Parasoul in the frozen survey. Across the roster, the point traces alone leave timing boundaries, geometry, resource progression, knockdown recovery and OTG, enabled bursts, detailed object lifetimes, reserve behavior, intro attachments and optimized Windows validation for the corresponding independent checks.

## Grounded reserve commands

[`roster_reserve_commands.py`](../scripts/roster_reserve_commands.py) repeats 12 **existing** named mirror trials under the fixture label `reserve command state`. Each of the three actions includes both player slots and directions. They are part of the reserve inventory, separate from the 48 point probes. The dispatcher must take the installed command, populate its latch and retain the reserve role. The old frame cache remains available. Together the 12 measurements preserve 916 original ticks before the first changed observation or through the previous end.

| Assist | Measured behavior |
|---|---|
| Valentine 22, Savage Bypass H | Target 200 takes 201 and then 202 on tick 21. The previous isolated scan wrote absolute X separation. Original routine `004981D0` gives signed body gaps −91 and −181 at ticks 37 and 38. The latter invokes the earlier exit from pose 664, after 38 identical ticks. Pose 665 has speed 11.5 in the direction of travel, with no attack. The new action lasts 75 ticks instead of 79. |
| Robo-Fortune 12, Theonite Beam H | All 104 original ticks are unchanged. Record variants in 164 inspect role 1B. The reserve retains pose 397 on tick 60. A diagnostic run with only 1B changed to point reproduced the earlier host's pose 399 and 78 ticks. |
| Robo-Fortune 18, Drone Salvo | Command 174 dispatches to 126. In the earlier fixture, requests were counted and then discarded, leaving four free head slots through the 480-tick limit. The paired object clock executes Head_Spawn on child 2. It decrements the owner's 6A on ticks 20, 107 and 194. The first observable change at tick 87 is the absence of an extra child 73. Moves 126 and 127 alternate through two rotations, then the action reaches Uncrouching after 226 ticks. |

W48 `build/roster-first48/reserve-commands` measured 1,620 original ticks with bank `77c4e0609a4b3ffe89e2a78aeffe04f32585309cae776afb0ca2e90b98539cbb`. Valentine matched all four. Robo-Fortune had eight differences. The W48 host comparisons cover 824 overlapping ticks in total. The isolated follow-up retained the reserve role and allowed the authored immediate links through moves 127 and 128. It matched the 12 commands through completion. Across all 692 Valentine and Robo-Fortune reserve controls, including the separate throw camera references, it matched 28,140 ticks and restoration. All 676 prior positive outcomes stayed positive, the eight differences now matched, and eight equal-frame misses remained unchanged.

~~~powershell
python -B scripts/roster_reserve_commands.py --build build/roster-w48 --out build/roster-first48/reserve-commands
python -B tests/roster_reserve_commands_test.py --reports build/roster-first48
~~~

The offline check expects the same host in `reserve` and `reserve-commands`. It verifies the original cache digests, exact inputs, dispatch, roles, first changes, head counts and departures. Use `--require-match` for a host expected to agree on all 12.

## Separate gates

On W41 the 1,088 team selector samples, 1,924 first-action assist ticks and 136 first-impact mirror trades all matched. Keep these independent from longer reserve checks. The first W41 outgoing tag traces diverged on all 136 full-startup trials. The wider reserve harness reports later builds separately, including negative DHC selector controls where required. Its counts of checked ticks can include one-tick negative samples alongside longer successful commands. Use `--teams` with a directory containing only same-build tag, reserve and sequel results. See [reserve checks](roster-reserve.md) and [intro checks](roster-intros.md) for their scopes. Optional `--evidence` accepts per-character status, checked count, gaps and evidence path from the independent reports.

A point comparison covers the supplied inputs, initial states, public fields, orientations and tested duration. It cannot certify every branch or object, an optimized playable build, or an untested opponent. The broader first-pass status and deferred matchups remain in [CHARACTER_PARITY.md](../CHARACTER_PARITY.md) and [DEFERRED_MATCHUPS.md](../DEFERRED_MATCHUPS.md).
