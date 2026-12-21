# First-pass measurements for the remaining 17 fighters

Filia is the one fighter with a completed first pass. All 17 fighters below are **partial**. Opponents are limited to the mirror and Filia. See the [combat ledger](../CHARACTER_PARITY.md) for the separate 20,166-input survey and [coverage guide](roster-first-pass.md) for what still needs verification.

## W53 checkpoint

The point and team programs used `ddd61772`. The intro program used `abc150ca`. Every character has a report for each group. The groups overlap, so their totals should stay separate.

- All 1,072 additional point cases agreed through 183,824 frames with restored playback. The original performed the intended action in 944 cases. The other 128 had identical observations and remain notes.
- All 136 outgoing tag starts agreed through 4,624 ticks. The earlier W41 run differed on every one. The fix chooses the correct slot entry before the taunt and advances a single animation clock.
- All 312 reserve super trials agreed over 6,232 ticks. These include 296 starts and 16 checks that unprepared reserves reject the command. Camera bounds on the controlled handoff are supplied to both sides. This does not independently test the camera.
- The narrower checks passed 1,088 team command selections, 1,924 assist selections and initial ticks, and 136 mirror trades through first contact. They provide no credit for recovery.
- Intro comparisons sampled 50,554 body ticks and 55,636 paired prop states. The named attachment fixture installs the body sprite before testing its markers. That correction exposed one previous false agreement on Beowulf’s chair. A comparison that stops before completion remains open even if the measured prefix agreed.

The W44 inventory lists 9,931 root moves, 204,592 input links, 36,530 state links and 1,005 child tables. Of 2,415 destinations reached by input links, 1,047 have dedicated inputs. The remaining 1,368 include internal dispatch, reaction, posture and team states. They are review items. They do not each correspond to a missing move. See `build/roster-first44/review/queue.jsonl`.

## Per-fighter results

Point counts are additional matching replays. Reserve counts cover named actions, attacks through first contact and throws through escape or release. Each reserve pass requires the requested outcome. Notes are fully compared original misses with the same result in restored execution. Different includes any disagreement even if the original missed. Short means the comparison was unsupported or incomplete. Errors are reported separately. Ticks are compared reserve ticks, including measured prefixes.

| Fighter | Point | Reserve passed | Notes | Different | Short | Errors | Ticks | Corrected intros matched | Different | Short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Parasoul | 88 | 360/372 | 12 | 0 | 0 | 0 | 12,800 | 12/12 | 0 | 0 |
| Peacock | 96 | 360/368 | 8 | 0 | 0 | 0 | 14,460 | 16/16 | 0 | 0 |
| Umbrella | 56 | 332/348 | 16 | 0 | 0 | 0 | 14,512 | 12/12 | 0 | 0 |
| Cerebella | 72 | 356/372 | 16 | 0 | 0 | 0 | 11,968 | 12/12 | 0 | 0 |
| Ms. Fortune | 48 | 344/344 | 0 | 0 | 0 | 0 | 13,012 | 12/12 | 0 | 0 |
| Painwheel | 56 | 352/352 | 0 | 0 | 0 | 0 | 12,604 | 12/12 | 0 | 0 |
| Valentine | 72 | 348/348 | 0 | 0 | 0 | 0 | 13,736 | 12/12 | 0 | 0 |
| Double | 56 | 324/340 | 16 | 0 | 0 | 0 | 13,392 | 12/12 | 0 | 0 |
| Squigly | 56 | 332/340 | 8 | 0 | 0 | 0 | 11,408 | 12/12 | 0 | 0 |
| Big Band | 88 | 348/356 | 8 | 0 | 0 | 0 | 12,716 | 16/16 | 0 | 0 |
| Fukua | 56 | 348/352 | 4 | 0 | 0 | 0 | 10,984 | 16/16 | 0 | 0 |
| Eliza | 96 | 356/356 | 0 | 0 | 0 | 0 | 16,492 | 12/12 | 0 | 0 |
| Beowulf | 40 | 320/336 | 16 | 0 | 0 | 0 | 13,332 | 12/12 | 0 | 0 |
| Robo-Fortune | 48 | 336/344 | 8 | 0 | 0 | 0 | 14,404 | 12/12 | 0 | 0 |
| Annie | 64 | 348/352 | 4 | 0 | 0 | 0 | 11,268 | 12/12 | 0 | 0 |
| Black Dahlia | 40 | 312/364 | 52 | 0 | 0 | 0 | 13,904 | 12/12 | 0 | 0 |
| Marie | 40 | 360/360 | 0 | 0 | 0 | 0 | 13,908 | 16/16 | 0 | 0 |
| Total | 1072 | 5836/6004 | 168 | 0 | 0 | 0 | 224,900 | 220/220 | 0 | 0 |

The [same-reference regression test](../tests/roster_reserve_regression.py) preserved all 5,500 confirmations and 152 equal misses from the primary W52 bank on W53. The table uses the [combined comparison](../scripts/roster_reserve_combined.py), which checks the simulator digest, input identity, original banks and the prior observations before replacing any row. It counts an input once even when several probes exercise it. The camera, child, follow-up, direction, kick, punch and command probes cover different limits of the isolated test.

The combined reserve ledger went from 472 different and 52 incomplete on W46 to 36 different on W48 and four different on W49. On W50 all 6,004 inputs have a complete matching comparison. Twelve Eliza, eight Marie, eight Robo-Fortune and four Umbrella cases closed between W48 and W49. These corrections include the held throw direction, the repeated child spawn, the reserve role and the transition out of Slurp 'n' Slide. In the wider intro test, the Big Band landing and Robo-Fortune parts corrections closed eight more cases. The combined report validates 20 extended endings against their old prefixes. Black Dahlia's linked rider corrected the car ending and two partner timing expectations on W50. The report retains the earlier endpoint observations.

### Heavy Gigan punch

The [Gigan probe](../scripts/roster_reserve_punch.py) replaces exactly four earlier rows at a gap of 1,300. The isolated dummy could not accept this hit. Each live pair preserved the 115 earlier ticks, then matched the contact at tick 115, 1,000 damage, 16 victim stop ticks and 11 fist stop ticks. The host and restored run agree with all 25 fields through departure at tick 145. The original alone continues to the object removals at ticks 248 and 304. The earlier isolated attempts stay visible inside each replacement. The [contact test](../tests/roster_reserve_punch_test.py) checks this setup. The far controls remain separate.

## Recovery and team controls

The [roll and burst controls](roster-recovery.md) confirmed 2,176 directional recoveries, 544 close burst contacts and 544 far bursts with no impact. All 3,264 probes matched over 307,904 ticks. The original-only extensions reproduced 297,184 previously observed ticks. For every fighter, 128 rolls and 64 burst attempts cover both sides, both facings and both eligible opponents. The [Stunt Double suite](roster-stunts.md) adds 48 tests per fighter. The original rejected all 272 low-meter attempts. All 544 funded requests debited the outgoing player at tick 4, switched active players at tick 19 and entered the intended assist. Those 816 checks cover 28,208 ticks in total.

## What remains

- W53 matched 220/220 intro playbacks with restored execution. On W52 the original ran a new child with marker 3A before the next spawn. This exposed four Beowulf FingerPoint differences at ticks 32 or 36 and eight Marie differences at tick 11 for Walk and tick 5 for c.MK Dash. W53 preserves the original ordering. Its separate held-button choice run differed on all 408 inputs. See `build/agent-character/p14/release/w53-choice.json`. Sound and rendered pixels remain outside the comparison.
- Parasoul is first in review. Her 12 reserve misses match through 52 ticks each. See the [positive action controls](parasoul-outcomes.md) and [projectile checks](roster-inventory.md). All 64 bounce tests agree after preserving the input scan during j.D+MK hitstop. Filia’s incoming normals now start the defender’s hurt record on the impact tick. The [additional attacks and contact checks](parasoul-followups.md) match all 576 input streams over 101,129 ticks. The original confirmed 538 intended actions and missed 38. The [transition audit](parasoul-transition-audit.md) verified 2,440 distinct point input IDs across 390,913 ticks, counting 2,294 confirmed outcomes and 146 equal misses. The 576 cases are included in that total. All 544 extended walk-return probes matched over 52,224 ticks. The 216 resource cases now agree over 38,056 ticks, including Parasoul’s Egret lockout and meter checks. The separate zero-meter throw checks have 20 W53 differences across Parasoul and Umbrella.
- The 48 additional command attempts on Umbrella, Cerebella and Fukua agree across all 19,128 ticks. The original performed 32 actions and missed 16. These are separate from the point column.

The 136 dedicated corner trials agreed through 19,744 frames. They cover both player assignments, both directions and both allowed opponents. Initializing body history before the camera moves fixed 132 first-tick differences. Big Band's four previously matching controls still agree.

## Windows and comparison controls

The W53 playable executable is `d2c936bc`. Filia’s suite passed. Of the 30 selected Windows tests, 29 passed. The mixed `peacock-interceptions` test reported 750 samples against the expected 748. All 584 eligible samples agreed with the original, including 260 interceptions and 160 protected points. Keep the full test open in the [deferred matchup log](../DEFERRED_MATCHUPS.md). W53 also passed 10,824 damage comparisons and eight long Valentine controls spanning 12,000 ticks.

The original command matcher and transition selectors agreed with all 3,080 jab cancel checks, 4,752 single normal inputs and 4,032 competing inputs. For Peacock, 88 full original replays distinguish a fresh normal on the tick the jab expires from a whiff cancel. The original rejects a tap on tick 21 and accepts the new action on tick 22. Argus now checks all seven beam segments at the shared spawn position and at their first marker one tick later.

## Reproduction

Use the [inventory and comparison commands](roster-first-pass.md), [reserve fixtures](roster-reserve.md) and [intro fixtures](roster-intros.md). Keep each binary with its own reports and reference dependencies. The following commands use the saved W53 probes. The review omits Windows evidence because the mixed regression failed.

```powershell
python -B tests/roster_reserve_regression.py --before build/roster-first52/reserve --after build/roster-first53/reserve --old-build build/roster-w52 --new-build build/roster-w53
python -B scripts/roster_reserve_combined.py --build build/roster-w53 --reserve build/roster-first53/reserve --camera build/roster-first53/reserve-camera --children build/roster-first53/reserve-children --followup build/roster-first53/reserve-followup --direction build/roster-first53/reserve-direction --kick build/roster-first53/reserve-kick --commands build/roster-first53/reserve-commands --punch build/roster-first53/reserve-punch --out build/roster-first53/reserve-manifest.json
python -B tests/roster_recovery_test.py --reports build/roster-recovery53 --build build/roster-w53 --before build/roster-recovery3  --require-match --evidence build/roster-recovery53/evidence.json
python -B scripts/roster_first_pass.py --build build/roster-w53 --reports build/roster-full53 --supplement build/roster-first53/point --native-extensions --teams build/roster-first53 --narrow build/roster-first53 --evidence build/agent-character/p14/release/w53-combined.json --evidence build/roster-recovery53/evidence.json --corner-reports build/roster-first53/corners  --out build/roster-first53/review --reserve-manifest build/roster-first53/reserve-manifest.json
```

Use `build/roster-first53/review` for the W53 queue. The separate selector and zero-meter panels are tracked in the [restart notes](roster-w53-checkpoint.md). The generated inventory and queue distinguish untested destinations from measured differences. Keep incidents involving two unfinished fighters in the [deferred matchup log](../DEFERRED_MATCHUPS.md).
