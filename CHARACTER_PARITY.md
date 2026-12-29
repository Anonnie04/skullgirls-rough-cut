# Character parity

The [current destination ledger](docs/roster-destination-completion-progress.md)
accounts for all **1,644 residual destinations: 1,630 active verified,
14 inactive in the supplied original, and zero unresolved**. Implementation
accounting remains **290 historical + 106 new paths + 1,234 existing verified**.
The inactive entries add no implementation or legal-entry credit.

The latest full build passes **164/164 tests**, plus **216/216 bot matches**;
the [AI acceptance](docs/ai-completion-handoff.md) retains its separate counts
for new callbacks, local script repairs and existing code verified. Full-character acceptance
still has [six shared workstreams](docs/character-completion-audit.md): current-build
revalidation, ordered input routes, live defense/recovery, complete teams,
mixed interactions and presentation. The historical survey below is pinned
to its recorded build, not the latest runtime.

The [C64 bounded character first pass](docs/roster-first-pass64.md) is complete
for all 17 remaining fighters: every full default suite passes on the shared
build, and all 20,166 frozen combat replays still agree. The wider acceptance
requirements below remain separate from this user-agreed milestone.

The [original-function destination pass](docs/roster-destination-audit.md) provides
original-derived pseudocode for all 1,644 residual destinations and a tested
shared dynamic-category port. Full route acceptance remains open.

One of 18 fighters has completed the wider first pass. Filia is the only eligible non-mirror opponent. The [deferred matchups](DEFERRED_MATCHUPS.md) and [project checklist](COMPLETION_CHECKLIST.md) cover work beyond the combat survey.

## Gameplay comparison

**20,166 of 20,166 combat replays match (100%)** across all 18 fighters on W57 `887b0298`. The checks cover 3,174,528 original frames, including 99,792 from Filia’s 622 separate cases. A match requires identical gameplay observations throughout the full input and consistent restored execution.

The [combat queue](docs/roster-open.md) is empty. The status column tracks the wider first pass. A complete combat survey covers the listed inputs. The wider pass also requires move inventories, team mechanics, intros and additional matchups.

<!-- roster-summary -->
The 17 measured fighters have **19,544 matches out of 19,544** on W57 `887b0298`. The pass rate across all generated combat cases in these reports is **100.0%**. The comparison checked 3,074,736 frames, including 3,074,736 in matching cases. The rollback replay differed in 0 cases.

Every original trace reached its final input. There were no execution errors.

Movement alone matched 2,472 of 2,472 inputs across 253,848 measured frames.

### Survey notes

In 1,225 inputs the original missed the requested action. Another 36 lacked a successful meter control. All recorded frames and restored replays agree in these cases. The gameplay totals include them as matches. Their original grades and reasons are recorded separately in `build/roster-outcomes.json`. A frame difference always remains open, even if the requested action was missed.
<!-- /roster-summary -->

| Character | Status | Generated | Matched | Different | Incomplete | Compared frames | Last build | Next checks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Filia | FIRST PASS COMPLETE | 622 | 622 | 0 | 0 | 99,792 | 887b0298 | Full-match team timing beyond this pass |
| Parasoul | Partial (combat survey complete) | 1,360 | 1,360 | 0 | 0 | 215,880 | 887b0298 | Separate team and move inventory checks |
| Peacock | Partial (combat survey complete) | 1,224 | 1,224 | 0 | 0 | 194,168 | 887b0298 | Linked summons, helpers and team coverage |
| Umbrella | Partial (combat survey complete) | 1,144 | 1,144 | 0 | 0 | 179,336 | 887b0298 | Hunger and rendered prop through team intros |
| Cerebella | Partial (combat survey complete) | 1,144 | 1,144 | 0 | 0 | 167,288 | 887b0298 | Command grabs, armor and deflection |
| Ms. Fortune | Partial (combat survey complete) | 1,056 | 1,056 | 0 | 0 | 153,816 | 887b0298 | Head detach, recall and assist contacts |
| Painwheel | Partial (combat survey complete) | 1,080 | 1,080 | 0 | 0 | 173,144 | 887b0298 | Flight cancels and Hatred Guard |
| Valentine | Partial (combat survey complete) | 1,168 | 1,168 | 0 | 0 | 184,720 | 887b0298 | Revival, counters and multi-hit projectiles |
| Double | Partial (combat survey complete) | 1,080 | 1,080 | 0 | 0 | 168,264 | 887b0298 | Transformation, Moai and team switches |
| Squigly | Partial (combat survey complete) | 1,184 | 1,184 | 0 | 0 | 188,064 | 887b0298 | Stance charges and release windows |
| Big Band | Partial (combat survey complete) | 1,072 | 1,072 | 0 | 0 | 169,016 | 887b0298 | Parries, five-bar super and team interruption |
| Fukua | Partial (combat survey complete) | 1,136 | 1,136 | 0 | 0 | 185,368 | 887b0298 | Shadow refunds and five-bar throw |
| Eliza | Partial (combat survey complete) | 1,112 | 1,112 | 0 | 0 | 170,688 | 887b0298 | Blood creation, Sekhmet and Vampire |
| Beowulf | Partial (combat survey complete) | 1,040 | 1,040 | 0 | 0 | 154,008 | 887b0298 | GrabMode positions, Hype, pin and referee |
| Robo-Fortune | Partial (combat survey complete) | 1,096 | 1,096 | 0 | 0 | 163,384 | 887b0298 | Headrones, beams and spending |
| Annie | Partial (combat survey complete) | 1,312 | 1,312 | 0 | 0 | 215,968 | 887b0298 | Star Power and tag transitions |
| Black Dahlia | Partial (combat survey complete) | 1,216 | 1,216 | 0 | 0 | 202,984 | 887b0298 | Ammunition, detonations and summons |
| Marie | Partial (combat survey complete) | 1,120 | 1,120 | 0 | 0 | 188,640 | 887b0298 | Mortuary Charge and reflection |

## Closing the W37 combat queue

The [native comparison audit](docs/roster-native.md) accounts for all 774 cases on W40. The W37 executable already matched 196 corrected or extended original measurements. The other 578 required changes to gameplay or the trace observer. The audit retained every earlier match and compared all 176 previously incomplete traces against their saved prefixes.

W39 cleared 750 cases. [Valentine’s Operation](docs/roster-operation.md) supplied the last 24 on W40, adding 6,168 measured frames. The 317-tick inputs end while the opponent is still captured. The longer cinematic checks are separate from the main count.

W41 (`ddafb761`) repeated the same 20,166 combat matches. Eight longer Operation inputs match through release and recovery on all 12,000 ticks, including restored execution. The paired runtime (`2af718c3`) passed 30 selected Windows tests. All 1,208 roster regressions, 10,824 damage checks and Filia’s 176 additional cases passed.

W53 (`ddd61772`) retained all 19,544 non-Filia matches, with the same inputs, reference banks and original grades as W52. The matching optimized Filia run passed 622 combat comparisons through 99,792 ticks and all 176 team and intro tests. See `build/roster-full53` and `build/filia-parity/roster-w53/summary.json`.

## Wider first pass

The [first-pass results by fighter](docs/roster-first-results.md) cover all 17 remaining fighters on W53. All 1,072 extra point inputs and 136 dedicated corner trials agreed across 203,568 frames. All 136 outgoing tag starts and 312 reserve super probes matched. The narrower checks confirmed 1,088 team command selections, 1,924 initial assist ticks and 136 first-impact trades.

The full reserve tests confirmed 5,836 outcomes in 6,004 cases. Another 168 original misses matched throughout. All 224,900 reserve ticks agreed after the paired Marie heavy punch check. All 220 intro playbacks match after fixing the order in which newly spawned children execute. The separate held-button selector still differed on all 408 W53 inputs. The [inventory queue](docs/roster-first-pass.md) separates missing coverage from gameplay differences.

All 3,264 [roll and burst comparisons](docs/roster-recovery.md) matched over 307,904 ticks. The [Stunt Double suite](docs/roster-stunts.md) confirmed 544 entrances and 272 low-meter rejections in 28,208 ticks. These checks start from prepared states.

Parasoul is first in review. Her 372 reserve cases had 360 confirmed outcomes and 12 identical misses, with no differences or stops. All 12 intros matched. Her [command audit](docs/parasoul-transition-audit.md) covers 2,440 distinct point inputs and 390,913 ticks, including 2,294 confirmed actions and 146 identical misses. All 544 walk-return cases now match. The [Peacock audit](docs/peacock-transition-audit.md) verified 1,840 point inputs over 286,096 ticks. Filia’s suite and 29 of 30 selected Windows tests passed. The mixed interception count remains [deferred](DEFERRED_MATCHUPS.md).

## Shared combat corrections on W37

The W31 baseline matched 17,854 of the same 20,166 gameplay inputs when measured on the same basis. W37 retains all earlier gameplay matches and adds **1,538**. Of these, 356 are new since W36. The [timing checks](docs/roster-point-timing.md) cover guard, landing, throw, sweep, drill and impact timing.

Filia, Parasoul, Peacock, Fukua and Squigly matched their full combat surveys. Umbrella matched 1,120 full inputs. The other 24 are incomplete, with no differences in the available frames. Outside the main survey, all 120 [extra Parasoul inputs](docs/parasoul-outcomes.md) matched over 21,440 frames. All 120 [extra Peacock inputs](docs/peacock-outcomes.md) also matched over 21,272 frames, including the 24 airborne reactions that differed in W35. These supplemental inputs stay separate from the totals.

The [original survey audit](docs/roster-combat-results.md) retains the old action requirements for reproducibility. Under those rules, 1,412 of 3,367 previously open cases now pass and all 16,177 prior passes remain intact. The audit checks the [72 corrected original throw measurements](docs/roster-point-release.md) against independent evidence and 232 controls. 38 of the new survey passes use revised original observations. There were no earlier differences, new differences or rollback errors.

The [W36 to W37 comparison](docs/roster-record-timing.md) tracks all 982 earlier differences. Of those, 356 now agree in full, four reach a later unsupported capture and 622 still differ. Together with the earlier 148 incomplete inputs, the new capture stops bring the total to 152.

The optimized Windows executable `2e96df34` and the trace were built from the same gameplay sources. All 30 selected Windows checks passed. Filia repeated all 622 combat and 176 separate comparisons. The separate roster regression passed all 1,208 cases over 147,464 frames. These checks overlap the survey.

## Spawned-object repairs on W31

The [full audit](docs/roster-spawn-repairs.md) retained all 14,865 Preview 9 passes and added 1,312 across the same 19,544 inputs. The original evidence was remeasured for [128 inputs](docs/roster-spawn-regression.md#evidence-boundaries) with six corrections to the replay. The 17-character combat pass rate on W31 was 82.8%.

Of the 1,332 earlier spawned-object discrepancies, **1,092 passed (82.0%)**. Another 220 missed the requested action and 4 lack a successful control. All 16 remaining differences occur during Ms. Fortune’s Headsplosion. The [engine notes](docs/roster-spawn-engine.md) explain the 56 Parasoul repairs and shared contact timing. All 152 Parasoul child cases matched over 37,996 ticks. Across the full group of 2,872 original child stops, 2,520 now pass, 324 missed their intended action, 12 lack a successful control and 16 still differ.

Trace `b05a9b5a` and playable Windows executable `6c28a88d` were built from the same gameplay sources. The 30 selected Windows tests passed. Filia repeated all 622 combat cases over 99,792 frames and 176 separate cases. The separate roster regression passed 1,208 inputs over 147,464 frames. The [replay guide](docs/roster-comparison.md) gives the commands. The additional suites overlap the broader measurements and should be reported separately.

An internal [Gigan Laser diagnostic](docs/roster-spawn-regression.md#heavy-gigan-laser) still places one child at X 2,565 instead of 2,564 despite matching every measured combat field.

## Separate evidence

- The [Preview 9 spawn audit](docs/roster-spawn-results.md) verified complete original timelines for all 2,872 W24 child stops. Every one of the earlier 168,078 frames remained identical. Of the 672,396 frames checked in that release, 299,494 belonged to its 1,420 matching cases. The other inputs included 1,332 differences, 104 missed outcomes and 16 missing meter controls. All 96 [helper captures](docs/roster-spawn-captures.md) differed in Preview 9. The [W31 replay](docs/roster-helper-trace.md) matched all 96.
- The [full comparison](docs/roster-spawn-extensions.md) added 1,444 passes on the unchanged Windows build. This includes 24 other inputs whose positive meter controls now pass. All 13,421 earlier passes remain intact. The 1,020 newly exposed differences begin at or beyond the earlier stop. Two Black Dahlia reload inputs initially failed in the emulator. Both completed on isolated replay and both were graded different in that earlier report.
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
- The W37 optimized Windows playable was `runtime/skullgirls-main-menu.exe`, SHA-256 `2e96df34deb9ba034ae480afaec61282bfd98a7f69de6d9571f397d6a3a5fcf1`. The W37 trace executable from the same sources was `617a5a52`.
- The Windows intro regression now exercises all 18 mirrors, including Robo-Fortune. The handoff initializes facing and opponent direction for Cerebella, Peacock, Parasoul and Umbrella. The trade test covers Cerebella's kick at 800 units and her simultaneous hit against Gregor at 750. See [the independently measured contacts](docs/roster-reference.md#cerebellas-kick-against-gregor).
- Optimized Umbrella probe `40a07501` matched 116 passive hunger checks over 2,512 manager ticks, 48 active checks over 5,232 ticks and 12 entrance comparisons over 2,220 owner and 4,940 child ticks. The Float Down proxy used to drop below the floor. The canopy's sampled attachment and handoff already agreed. No separately named rake was found. These comparisons do not check rendered pixels.
- Ten additional Windows checks passed in `build/roster-tests21a.log` and `build/roster-tests21b.log`. The earlier eleven-test run in `build/roster-tests13.log` failed `cerebella-moves`. The mirror super now captures at tick 45 without pre-block. A separate assertion involves a reflected Parasoul projectile. That test remains [deferred](DEFERRED_MATCHUPS.md) and was excluded from the ten-test rerun.
- The initial survey on 374e5940 predates gameplay fixes and the corrected throw attachment globals. Use it for triage only. The alignment of throw anchors in the old original fixture was incomplete.

## Work queue

The [continuing full-acceptance queue](docs/roster-full-acceptance.md) assigns
one agent to each of the remaining 17 fighters and includes the newly
requested live team, move-coverage and presentation requirements.

The [17-agent implementation report](docs/roster-character-agents.md) records the character fixes and the additional mobility and guard-counter corrections. W57 (`6ff89d62`) remains the earlier bounded checkpoint; its [record](docs/roster-w57-checkpoint.md) preserves the exact tests and original banks. The sealed common candidate is C62 (`8e69407a`, trace `8bde29dc`), preserving all 20,166 combat replays and the original action grades. Its resource checks, corrected default fixtures and remaining move/team/presentation work are tracked in [remaining character acceptance](docs/roster-full-acceptance.md). C61's broader default failures and all failed private proposals remain recorded. The [W53 checkpoint](docs/roster-w53-checkpoint.md) remains historical.

1. Reproduce the frozen combat survey with the [native comparison guide](docs/roster-native.md). Keep `build/roster-issues.json` for frame differences, incomplete traces and execution failures. Identical original action misses stay in `build/roster-outcomes.json`.
2. Continue the wider pass in roster order, starting with Parasoul, Peacock and Umbrella. Check the remaining input destinations against each installed move table. Record state-only and partner-dependent transitions separately from playable commands.
3. Extend the verified [held entrance selections and zero-meter throws](docs/roster-character-agents.md) to the remaining scene and team contexts. Preserve the existing reserve, intro, resource and Stunt Double results and keep original misses separate from confirmed actions.
4. Check [Marie’s child-position diagnostic](docs/roster-spawn-regression.md#heavy-gigan-laser) and the remaining character-specific work in the table. [Ms. Fortune’s head setup](docs/roster-head-setup.md) now covers the measured recall and super inputs.
5. Recheck all previously matching gameplay traces, Filia and the Windows build after shared changes. Keep unverified opponent pairs in the [deferred file](DEFERRED_MATCHUPS.md).
