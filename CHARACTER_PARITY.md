# Character parity

One of 18 bounded first passes is complete. Only Filia is eligible as a non-mirror opponent. See [deferred matchups](DEFERRED_MATCHUPS.md) for the pool and pending interactions. The [full project checklist](COMPLETION_CHECKLIST.md) has a wider scope.

## Combat results

Counts are per input stream. Compared frames include checked prefixes of failed and unsupported streams. A difference in a checked prefix counts as a failure even if the reference later stops. The fighter table combines unsupported cases and missed outcomes in its Unsupported column. The summary reports them separately. Build identifiers are SHA-256 prefixes of the Windows trace executables. The final column identifies the next character-specific work. All unfinished characters still require full coverage review and release regression gates.

<!-- roster-summary -->
The 17 measured fighters have **14,865 matches out of 19,544** on `643de77a`. The comparison checked 3,047,496 frames, including 2,083,996 in matching cases. The rollback replay differed in 0 cases.

Of the 4,679 open cases, 3,806 differed, 266 were unsupported, 607 missed the intended outcome and 0 had execution errors. Unsupported cases include missing successful meter controls (152), character callbacks (88), special captures (26).

Movement alone covered 2,472 inputs over 253,848 frames. Of these, 2,423 matched, 0 differed, 0 hit unsupported steps, 49 missed the requested action and 0 had execution errors.

### Where the original replay stopped

This table includes streams that already differed before a later stop. Full-length inputs missing a successful meter control are excluded. These are subsets of the counts above.

| Stop | Incomplete traces | Already differed | Classified unsupported |
| --- | ---: | ---: | ---: |
| Child requests | 0 | 0 | 0 |
| Conditional or capture descriptors | 0 | 0 | 0 |
| Simultaneous strikes | 0 | 0 | 0 |
| Character callbacks | 88 | 0 | 88 |
| Special captures | 80 | 54 | 26 |
| Throw records | 8 | 8 | 0 |
| Total | 176 | 62 | 114 |
<!-- /roster-summary -->

| Character | First pass | Generated | Passed | Failed | Unsupported | Compared frames | Last build | Next checks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Filia | FIRST PASS COMPLETE | 622 | 622 | 0 | 0 | 99,792 | 643de77a | Full-match team timing beyond this pass |
| Parasoul | Partial | 1,360 | 1,190 | 100 | 70 | 215,880 | 643de77a | Cross-up recoil, air hitstop and integrated tear contacts |
| Peacock | Partial | 1,224 | 1,088 | 78 | 58 | 194,168 | 643de77a | Landing guard order, linked summons and contact callbacks |
| Umbrella | Partial | 1,144 | 748 | 362 | 34 | 177,552 | 643de77a | Rendered prop, air recovery, hunger on contact |
| Cerebella | Partial | 1,144 | 984 | 96 | 64 | 165,512 | 643de77a | Command grabs, armor and deflection |
| Ms. Fortune | Partial | 1,056 | 886 | 138 | 32 | 153,816 | 643de77a | Head detach, recall and assist contacts |
| Painwheel | Partial | 1,080 | 828 | 212 | 40 | 173,144 | 643de77a | Flight cancels and Hatred Guard |
| Valentine | Partial | 1,168 | 934 | 192 | 42 | 178,552 | 643de77a | Revival, counters and multi-hit projectiles |
| Double | Partial | 1,080 | 914 | 146 | 20 | 168,264 | 643de77a | Transformation, Moai and team switches |
| Squigly | Partial | 1,184 | 960 | 184 | 40 | 188,064 | 643de77a | Stance charges and release windows |
| Big Band | Partial | 1,072 | 844 | 208 | 20 | 168,624 | 643de77a | Parries, five-bar super and team interruption |
| Fukua | Partial | 1,136 | 832 | 288 | 16 | 185,368 | 643de77a | Shadow refunds and five-bar throw |
| Eliza | Partial | 1,112 | 776 | 216 | 120 | 155,504 | 643de77a | Blood creation, Sekhmet and Vampire |
| Beowulf | Partial | 1,040 | 660 | 332 | 48 | 152,072 | 643de77a | Hype, pin, regrabs and referee |
| Robo-Fortune | Partial | 1,096 | 727 | 288 | 81 | 163,384 | 643de77a | Headrones, beams and spending |
| Annie | Partial | 1,312 | 804 | 428 | 80 | 215,968 | 643de77a | Star Power and tag transitions |
| Black Dahlia | Partial | 1,216 | 810 | 306 | 100 | 202,984 | 643de77a | Ammunition, detonations and summons |
| Marie | Partial | 1,120 | 880 | 232 | 8 | 188,640 | 643de77a | Mortuary Charge and reflection |

## Separate evidence

- The [spawn audit](docs/roster-spawn-results.md) verified complete original timelines for all 2,872 W24 child stops. Every one of the earlier 168,078 frames remained identical. Of the 672,396 frames now checked in this group, 299,494 belong to the 1,420 matching cases. The remaining inputs include 1,332 differences, 104 missed outcomes and 16 missing meter controls. All 96 [helper captures](docs/roster-spawn-captures.md) still differ from the Windows trace.
- The [full comparison](docs/roster-spawn-extensions.md) added 1,444 passes on the unchanged Windows build. This includes 24 other inputs whose positive meter controls now pass. All 13,421 earlier passes remain intact. The 1,020 newly exposed differences begin at or beyond the earlier stop. Two Black Dahlia reload inputs initially failed in the emulator. Both completed on isolated replay and both are graded different in the final report.
- Filia's Release rerun on 15 December 2026 passed all 13 original tests, 622 combat comparisons, 54 named assist, 48 assist strike, 12 assist throw, 32 team, 6 reserve super and 24 intro comparisons. The selected Windows regressions passed 30/30. See `build/filia-parity/roster-w24/summary.json` and `build/roster-windows24.log`.
- After the spawn extension, Filia repeated the 13 original tests, all 622 combat comparisons over 99,792 frames and all 176 separate comparisons. See `build/filia-parity/roster-spawns/summary.json`. The separate 1,208-case roster regression also passed all 147,464 frames in `build/roster-regression-spawns` with no rollback differences. The Windows executables are unchanged.
- The native response selector now distinguishes a pending launch during hitstop from an ordinary ground hit. This exposed four former false matches for Filia at ticks 132 and 144. Preserving the pending launch fixed all six Ringlet-to-Gregor comparisons across 2,060 frames on `30cabd6d`. See [the original traces](docs/roster-reference.md).
- Never sum overlapping projectile, combat, team and regression suites. They check different properties.
- The [original-only extension audit](docs/roster-extension-results.md) used the same Windows trace `49669b5e` before and after extending the reference. All 11,749 prior matches were retained. Another 1,396 passed. The extra 314,340 checked frames exposed 506 differences. All 100,028 earlier frames in changed records were identical.
- The [build audit](docs/roster-build-results.md) measures earlier reference additions separately from gameplay changes. The [open cases](docs/roster-open.md) are grouped in `build/roster-issues.json`. A stream with an observed difference remains a failure even if a later step cannot be measured.
- At the W24 baseline, the original child stops had fallen from 4,328 to 2,872 across the same 19,544 inputs. The [conditional contact checks](docs/roster-contacts.md) resolved the previous descriptor gate in 720 cases. Of these, 640 ran farther and 80 encountered another limit on the same tick. In total, 388 matched, 258 differed, 66 remained unsupported and 8 missed the requested outcome. A separated hitbox on Eliza’s aerial summons does not verify a successful blood contact.
- The extended inventory has 19,544 combat streams and 3,074,736 input ticks. The 1,832 optional setup rows are excluded from combat totals. The 17 move tables contain 9,931 root moves and 2,415 input destinations.
- On trace build `49669b5e`, 1,088/1,088 team selectors and 1,924/1,924 first updates of named assists matched, covering 136 tags, 136 Stunt Doubles, 816 assist choices and 481 distinct named actions in both slots and directions. These probes end before full travel and contacts. See [the inventory notes](docs/roster-inventory.md).
- The [focused regression suite](tests/roster_regression.py) matched 1,208/1,208 cases over 147,464 ticks on `643de77a`, covering all 17 partial fighters. The suite includes delayed crossings, throw escapes, expired attack links, floor bounces, meter controls, Motor Brigade recovery and a stationary hit versus an airborne miss for Peacock's s.HP. See `build/roster-regression24`.
- The separate meter replay matched 128/128 threshold paths across 1,280 ticks and all 2,560 point meter samples on `49669b5e`. Full-combo meter gains and scaling remain open.
- [Parasoul's 432 toss probes and 32 Motor Brigade probes](docs/parasoul-peacock-projectiles.md) passed on optimized build `7a8ddca4` over 18,688 and 6,720 ticks respectively, with 18,856 child samples. Wheel and victim motion at the camera boundary are separate from Egret Charge. Her main comparison on `49669b5e` also matched all 72 sampled throw, escape and miss cases.
- [Peacock's 232 seeded projectile cases](docs/parasoul-peacock-projectiles.md) all matched on optimized probe `8c8bdb7f` over 67,704 paired ticks and 70,542 child observations. The order check reproduced all 60,184 saved-state checksums. The corrected Argus, Lenny and Goodfellas cases include prop timing, staged capture offsets, spawn height and slide entry. Unmeasured interactions remain open. See `build/roster-peacock24/peacock-combined.json`.
- During an earlier patch failure, `tests/peacock_moves_test.cpp` was restored from its Git version and reconstructed edits. Earlier local bytes could not be compared directly. The restored test retained the 195 earlier diagnostic strings and the 232 replay boundaries. Of the 232 earlier streams, 222 were unchanged and 10 reflected intentional Lenny and Goodfellas corrections.
- [Mirror trades](docs/roster-simultaneous.md) matched 136/136 assignments across 18,360 ticks through recovery. The two native contact orders agreed. There are 68 distinct physical streams because the two sides send identical inputs. Other simultaneous attacks and post-impact commands require separate evidence.
- [Paired projectile contacts](docs/roster-projectiles.md) exposed a late reaction entry and a second reset of the Stand clock after a sweep. The dedicated Peacock audit covers 156 streams and 228 damaging contacts. The Motor Brigade audit covers 40 streams with six hits each, including eight unmet meter rejection requests.
- The optimized Windows playable is `runtime/skullgirls-main-menu.exe`, SHA-256 `d1b7a809bcaa022c1f370216d27374c963a739e3abe0ca7fd0581ec295865399`. The trace executable from the same sources is `643de77a`. The table identifies the trace used for each comparison.
- The Windows intro regression now exercises all 18 mirrors, including Robo-Fortune. The handoff initializes facing and opponent direction for Cerebella, Peacock, Parasoul and Umbrella. The trade test covers Cerebella's kick at 800 units and her simultaneous hit against Gregor at 750. See [the independently measured contacts](docs/roster-reference.md#cerebellas-kick-against-gregor).
- Optimized Umbrella probe `40a07501` matched 116 passive hunger checks over 2,512 manager ticks, 48 active checks over 5,232 ticks and 12 entrance comparisons over 2,220 owner and 4,940 child ticks. The Float Down proxy used to drop below the floor. The canopy's sampled attachment and handoff already agreed. No separately named rake was found. These comparisons do not check rendered pixels.
- Ten additional Windows checks passed in `build/roster-tests21a.log` and `build/roster-tests21b.log`. The earlier eleven-test run in `build/roster-tests13.log` failed `cerebella-moves`. The mirror super now captures at tick 45 without pre-block. A separate assertion involves a reflected Parasoul projectile. That test remains [deferred](DEFERRED_MATCHUPS.md) and was excluded from the ten-test rerun.
- The initial survey on 374e5940 predates gameplay fixes and the corrected throw attachment globals. Use it for triage only. The alignment of throw anchors in the old original fixture was incomplete.

## Work queue

The [first-difference index](docs/roster-open.md) gives replayable examples for every partial fighter. The per-case queue in `build/roster-issues.json` is generated with the table by [roster_status.py](scripts/roster_status.py). Each group retains the input path, case IDs, build, status, first tick and differing fields or open reason. See the [replay guide](docs/roster-comparison.md) for commands. The default combat inventory excludes the optional delayed crossing, separate team, intro, hunger and projectile suites.

1. Resume with `build/roster-spawns` and the [replay guide](docs/roster-comparison.md). The held-direction block after Parasoul’s descending back LK matches across all eight setups. The hit still differs. The isolated `parasoul.vs-filia.p1.j-b-wk-descent-hit.contact.r` replay in `build/roster-repro21` first differs at tick 39. Filia faces left with horizontal velocity +10 in the original and right with velocity −10 in the host. Verify the facing and impulse at impact. The live tear callback now runs through 20,140 ticks in 88 inputs. Of these, 80 match and 8 differ. Check the additional contact in `parasoul.vs-parasoul.p1.rapid-l.projectile.r` at tick 187 and the Soldier Call Point capture at ticks 110–111.
2. Check [Peacock landing and guard order](docs/parasoul-peacock-projectiles.md#unresolved-airborne-guard-order) at tick 52, j.MK block exits at ticks 66–67, throw stop at 105 and taunted item velocity at 385. Check the rendered Umbrella entrance separately from the matched size, position and timing samples.
3. Separate [the helper grab observer and gameplay timing](docs/roster-spawn-captures.md). Inspect the Windows opponent record when a helper holds the victim and compare the first attachment with the original. Check the [order of projectile hits](docs/roster-spawn-shots.md) for Valentine’s scalpels and Parasoul’s Crimson Hunting. Extend the remaining special captures, callbacks and commands following trades.
4. For Big Band’s crouching heavy punch, determine when the pending vertical offset enters world position. For Eliza’s aerial summons, verify the owner life cost and heavy variant’s vertical offset before measuring blood collection. Review missing outcomes, full team travel, meter and scaling during combos, counters, specific resources and intro attachments separately. Keep ineligible incidents in the deferred file.
5. Repeat Filia and broader Windows regressions after shared changes. Review all supported failures and update the optimized playable binary before promotion.
