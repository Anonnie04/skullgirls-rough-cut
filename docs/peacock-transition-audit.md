# Peacock first-pass command audit

W53 `ddd61772` matched the original on **1,840 distinct point inputs over 286,096 ticks**. Of those, 1,744 reached the requested action and 96 matched the original without reaching it. The [regression test](../tests/peacock_transition_audit_test.py) retains those notes and checks that no input is counted twice. Opponents are Peacock or Filia, with both player assignments and both starting facings.

## Point comparisons

Each folder below is relative to `build`. The supplemental directory `$p` is `build/agent-coverage/p16/pe`.

| Source | Inputs | Confirmed | Equal notes | Ticks |
|---|---:|---:|---:|---:|
| `roster-full53` | 1,224 | 1,136 | 88 | 194,168 |
| `roster-first53/point` | 96 | 96 | 0 | 21,032 |
| `roster-first53/corners` | 8 | 8 | 0 | 1,160 |
| `roster-recovery53` | 192 | 192 | 0 | 18,112 |
| `$p/prior-w53` | 120 | 120 | 0 | 21,272 |
| `$p/controls-w53` new inputs | 192 | 184 | 8 | 29,264 |
| Held dash landing | 8 | 8 | 0 | 1,088 |
| **Total** | **1,840** | **1,744** | **96** | **286,096** |

The [transition observer](../scripts/peacock_transition_audit.py) also samples 31 existing point inputs in the P1 right-facing Filia matchup. These 3,258 ticks come from ten ordinary comparisons, three point controls and 18 prepared recovery probes. Their original public frames were compared to the earlier W52 recordings and again to W53. Ordered native selections include immediate moves that leave no visible frame. The 31 repetitions are excluded from the totals. All host comparisons check uninterrupted and restored playback.

## Differences resolved

W52 `3873f44c` had 40 differing inputs in the 223-case transition report. W53 preserved every original timeline and the 183 previously agreeing results, including eight early teleport attempts. The [controls](../scripts/peacock_transition_audit.py) expose three causes.

| Control | First difference | Native action |
|---|---:|---|
| `select-air-f-8`, `select-air-b-8`, `select-kara-air` | 8 | Jump startup reaches rise 70 and scans again. The forward and backward branches go through 114 and 115 into 106 and 112. LP enters 118 and 134. |
| `select-guard-dash-18` | 18 | Preblock 392 enters 107 then 108 on the same tick. Input at 13 leaves 107 active until tick 16. |
| `select-air-b-9` | 51 | The camera limits horizontal displacement before floor contact shortens the step. With Peacock as P1 facing right against Filia, the original X is 1,019.3333129882812, compared with 1,018 on W52. The closer start also agrees. |

The shared launch helper in [main_menu.cpp](../src/main_menu.cpp) is used by Peacock and Parasoul. The extra immediate movement scans in [cerebella.hpp](../src/cerebella.hpp) are enabled for Peacock. The eight additional landing trials hold forward after a forward air dash. On 67 the original selects 110 → 111 → 37. Releasing forward at 76 selects 38, then Stand on 109.

## Command inventory

Peacock's installed root table has 548 moves, 3,051 records, 7,654 input links and 1,942 state links. The 67 child tables add 195 moves, 169 state links and three input links. The broad inventory named 64 of 136 point command destinations as direct targets. The other 72 destinations account for 1,989 incoming links. The [audit](../tests/peacock_transition_audit_test.py) resolves them using installed source indices and actual selected moves.

| Evidence | Destinations | Scope |
|---|---:|---|
| Point selector | 54 | 59 distinct source and destination pairs observed in the command samples. The report lists candidate input ordinals for each example. |
| Team selector | 13 | Three assist calls, two tags, Alpha Counter, three DHC choices, three full-charge drops and the assist taunt. |
| Displayed through a separate path | 1 | Crouching guard 409 appears via 406. The two incoming input selectors under review start from 415 and 416. |
| Entrance selectors | 4 | 540, 542, 544 and 546 belong to the separate intro tests. |

For 415 and 416, earlier link 6 targets 414 and later link 8 targets 409. Across 256 controlled native selector scans the two predicates both accepted 48 times. All ties entered 414. These synthetic checks vary the blocking flag, grounded flag and directional mask. They are excluded from combat counts. They demonstrate priority for this matrix only.

Team evidence uses the W53 reserve manifest, including 48 rows selected from the camera probe. It preserves the earlier observations for the 16 superseded throw differences. The combined 368 inputs comprise 360 confirmations and eight equal notes. Each of the 16 named dispatch checks for 174, 175, 176 and 213 matched. Team selections and introductory scenes are separate from point coverage.

The [held entrance button test](roster-intro-choices.md) reports a separate W53 issue before gameplay begins. The original single-button commands select 542, 544 or 540. The two input links to 546 at ordinals 6 and 7 of `IntroPose_Choice` 535 are outside those six controls. The [selected entrance tests](roster-intros.md) start at the chosen clips and do not prove the selection itself.

The [complete held-button comparison](../scripts/peacock_intro_buttons.py) measures all 63 nonempty attack-button masks in both slots and both facings. Its seed-one bank has 252 complete cue handoffs over 6,552 ticks: 24 single-button controls, 32 pure punch/kick group controls and 196 mixed controls. W53 differs on all 252; W56 `3de4767b` retains W55's 252 matches with identical restored execution and saved-output verification. The six single buttons select 542, 544 or 540. Pure groups select Car 546. Mixed punch-and-kick masks reject the button links and follow the authored random fallback; seed one happens to select Car. These controls overlap the existing single-button and Car checks and are excluded from point totals.

### Native mirror context for random fallback

The earlier selector fixture leaves a grounded Stand dummy as the opponent. That setup is insufficient for other random seeds: `IntroPose_Choice` tests the opponent's current move categories with original opcode `0x21`. The hosted mirror's unheld opponent starts at the installed cycle-zero selected entry: Paint 543 when testing P1 and Teleport 541 when testing P2. With seed zero, the original first random draw leaves state 12,345 in either setup. The Stand dummy admits Paint 542 for P1; the actual Paint opponent excludes that category and the next original predicate chooses Eye 544. This caused 98 apparent seed-zero differences at tick seven. No runtime change was needed.

The separate [mirror-context adapter](../scripts/peacock_intro_context.py) installs the opponent's original move pointer and current index before running the original selector. It derives the entries from the installed table and declared cycle and slot, then runs those selected native clips through tick seven to confirm that their categories have not changed. The bank records and hashes the declared context and all four native windows. Missing or changed context fails verification. Earlier scripts, input banks and reported results remain intact.

On W56, corrected seeds zero, one and twelve each retain W55's **252/252 inputs over 6,552 ticks**, including restored execution. Saved-output verification also passes for every bank. All 252 seed-one original timelines remain byte-for-byte identical to the earlier bank. The corrected seed-zero timelines retain every observation through tick six; only the 98 P1 mixed-mask selections change. See `build/agent-peacock/intro-context-original-audit.json`, `build/agent-peacock/intro-w56-exits.json` and the individual `intro-context-seed*-w56` folders. These comparisons cover one held actor against the declared mirror entrance; simultaneous two-human selection and other scene seeds remain separate.

### W56 projectile and movement checks

Peacock binary `85d0a601` retained all 232 W55 merged projectile matches over 67,704 ticks and 70,718 child observations. The reversed input order reproduced the same results, with 60,184 restored ticks. All 200 ordinary, eight weight and 24 super references were reused unchanged. The separate 72 ItemDropShadow selector checks passed against fresh originals over 21,624 ticks and 19,240 child observations, including 20,184 restored ticks and 32 hits. Those 72 inputs overlap the projectile suite and must not be added to its count. Reports are in `build/agent-peacock/w56-projectiles/peacock-combined.json` and `build/agent-peacock/items-w56.json`. The report identities, binary hashes and successful replay exits are collected in `build/agent-peacock/final-w56.json`.

All eight native walk-to-crouch traces agree with W55 through their full 106-tick inputs. They retain the original missed-action grades because they enter Crouching 22 and Uncrouching 23 without displaying Crouch 21. Fresh original memory reads confirm local velocity slot `9E` is −1 in both facings on tick 51 and zero on tick 52. Its world projection is −1 facing right and +1 facing left. The focused C++ assertion formerly confused these coordinate systems for the left-facing case; the assertion now checks the original local value and supplies both values in its diagnostic. The corrected direct `--takeoff` check passes on W56 in both directions, including copied-state restoration. See `build/agent-peacock/crouch-native55.json` for all eight original samples. The runtime drag correction is unchanged.

### W57 final replay

The immutable common build at `build/roster-w57` passes the frozen 252 held-button entries and each corrected context bank for seeds zero, one and twelve. Each panel checks 6,552 ticks, observes all 252 original commands and has zero restored-execution differences. All eight replay and saved-output verification commands exit zero. The four original `cases.z` files are byte-for-byte identical to W56, and every comparison result is unchanged. The W57 intro executable is `a4493e63`; the five held-button and four mirror-context offline regressions also pass.

Peacock executable `7960d497` passes the 232 merged projectile comparisons over 67,704 ticks and 70,718 child observations, including reversed input order and 60,184 restored ticks. The 200 ordinary, eight weight and 24 super references retain their W56 keys and byte-identical cache files. The reports-only verifier exits zero. All 72 item-selector comparisons also pass against fresh original executions: 21,624 ticks, 19,240 child observations, 20,184 restored ticks and 32 hits. Their original timeline hashes and comparison results are identical to W56.

The reports are in `build/agent-peacock/intro-buttons-w57`, `build/agent-peacock/intro-context-seed*-w57`, `build/agent-peacock/w57-projectiles/peacock-combined.json` and `build/agent-peacock/items-w57.json`. Full executable hashes, report hashes, original identities, reference checks and successful exits are recorded in `build/agent-peacock/final-w57.json`. The W56 evidence is preserved. These overlapping panels remain separate from the point total and do not establish simultaneous two-human selection, other entrance seeds or wider character completion. No runtime change was required for this final replay.

### Timing and follow-ups

- Air pushblock takes 415 → 417 → 418 on 27 in the mirror and 26 against Filia. Holding down-back at landing takes 372 → 389 on 67 or 68 respectively.
- A first-airborne LP cancels through 134 → 158 → 157 on 9. The grab begins on 16 and deals 1,000 damage in five hits. The back throw cancels through 120 → 145 → 147 on 5, grabs on 12 and deals 1,150 in six hits.
- The two Snap Out trials take 166 → 216 → 219 and 167 → 218 → 219 on 7. Each lands one hit for zero damage. These point trials do not switch reserves.
- Standing MK selects 124 → 54, 55 or 56 → 65 on 32 for forward, neutral or backward jump. It launches on 36. Two forward taps during retreat take 39 → 33 → 36 on 14. A two-punch cancel after LP takes 120 → 34 → 36 or 120 → 35 → 39 on 5.
- After George, the earlier quarter-circle-back LK in `select-teleport-16` produces no teleport in either implementation. The later `select-teleport-20` goes 194 → 183 → 186 on 21. Both land George for 650 damage.
- Two post-roll inputs start from prepared 266 and enter 444 → 447 on tick 0. Down selects 442 → 21 at 39. Two punches select 440 → 36 at the same time. These tests cover input selection from recovery, with no claim to have earned that state from neutral.

The windows are finite. In particular the victim can still be recovering at the end of the throw and snap trials, and the post-roll dash has not yet reached Stand at tick 99. A selected destination does not establish every incoming condition or every move-to-move transition. The [airborne projectile controls](peacock-outcomes.md) and [projectile guide](parasoul-peacock-projectiles.md) describe additional checks and their limits.

The later [live knockdown and OTG panel](peacock-live-otg.md) starts from neutral and follows the real sweep, projectile contact and both fighters' complete recovery. On W57 all 40 streams agree over 12,000 ticks. Twenty confirm an earned OTG hit, eight with the victim lying at Y zero; four missed Filia follow-ups remain notes without OTG credit. These are separate from the prepared recovery selectors above.

## Input links on ItemDropShadow

The [child selector test](../tests/peacock_item_selector_test.py) replays 72 existing [projectile probes](../scripts/peacock_projectiles.py) against fresh original runs. These belong to the projectile suite. They are excluded from the point total above. W53 `peacock-moves-test` `8e9b641f` agreed over 21,624 ticks and 19,240 child samples, with 32 total hits. Reversing the order reproduced the same traces. Restoring the host at the first live child replayed 20,184 ticks without checksum differences.

All three child input links are in `Peacock_ItemDropShadow` at index 32. In `WaitAndGrow` the observer logs the condition that actually matched on each native scan. Light, medium and heavy punch select zero-based ordinals 5, 6 and 7 respectively. Holding the initiating button for 1, 90 or 180 ticks enters `Triggered_WaitTillOkay` on tick 32, 98 or 188. In all cases state link 4 then selects `Triggered` on the next tick, when the first item 33 appears. These fixed samples do not establish every charge boundary or random draw.

## Reproduction

Use the corresponding point, recovery and team reports, the locally supplied original and the existing private caches. The measured artifacts are `$p/controls-w53`, `$p/items53.json` and `$p/prior-w53`. The example writes a separate replay. Omit `--cached` to produce a new private original bank, or omit `--before` if the earlier W52 report is unavailable. The historical sample uses the W52 input lists. The campaign check requires those same 31 inputs and original traces to be present in W53.

~~~powershell
$p = 'build/agent-coverage/p16/pe'
$q = 'build/agent-coverage/p11'
python -B scripts/compare-roster.py --jobs 1 --fast --build build/roster-w53 --cases "$q/peacock-extra.jsonl" --cache "$q/cache" --out "$p/prior-replay"
python -B tests/peacock_outcomes_test.py --reports "$p/prior-replay" --cache "$q/cache"
python -B scripts/peacock_transition_audit.py --build build/roster-w53 --out "$p/replay-w53" --cache "$p/reference" --base build/roster-full52 --point build/roster-first52/point --point-cache build/agent-coverage/p16/reference --recovery build/roster-recovery52 --cached
python -B tests/peacock_transition_audit_test.py --build build/roster-w53 --reports "$p/replay-w53" --before "$p/controls-w52" --cache "$p/reference" --teams build/roster-first53 --review build/roster-first52/review --out "$p/replay-w53/residual.jsonl" --point-cache build/agent-coverage/p16/reference --campaign build/roster-full53 build/roster-first53/point build/roster-first53/corners build/roster-recovery53 "$p/prior-replay"
python -B tests/peacock_item_selector_test.py --build build/roster-w53 --runner "$p/peacock-moves-test.exe" --out "$p/items-replay.json"
python -B scripts/peacock_intro_buttons.py --build build/roster-w53 --out build/agent-peacock/intro-buttons-replay --reference build/agent-peacock/intro-buttons-original/cases.z
python -B scripts/peacock_intro_buttons.py --build build/roster-w53 --out build/agent-peacock/intro-buttons-replay --verify-only
python -B -m unittest discover -s tests -p peacock_intro_buttons_test.py
python -B scripts/peacock_intro_context.py --build build/roster-w56 --out build/agent-peacock/context-replay --seed 0
python -B scripts/peacock_intro_context.py --build build/roster-w56 --out build/agent-peacock/context-replay --seed 0 --verify-only
python -B -m unittest discover -s tests -p peacock_intro_context_test.py
python -B scripts/verify-peacock-projectiles.py --build build/roster-w56 --out build/agent-peacock/projectiles-replay
python -B tests/peacock_item_selector_test.py --build build/roster-w56 --out build/agent-peacock/items-replay.json
~~~

The child test uses the corresponding `peacock-moves-test` executable. The measured snapshot is in `$p`. A regular build containing both the dump tool and this executable can instead use `--build` alone.

Omit `--reference` for a fresh held-button bank. The selector script checks original dependency hashes, all 252 input identities, the actual native command markers, full cue handoffs, ordinary playback and restored playback. `--verify-only` reconstructs comparisons from saved host inputs and output, checks the binary identity and rejects altered reports. A W53 selector replay exits 1 because its differences remain unresolved; use a new output folder and the new build for integration checks.

The five offline verifier regressions pass. They reject missing or reordered combinations, missing native command markers, incomplete cue handoffs, a group relabelled as a single choice, altered comparison results and modified restored output.

Four additional context regressions pass. They reject missing or changed context, an altered physical opponent slot and a native category window that stops early or changes moves before the selector query.

The integrated selector at `build/roster-intro54b` matches all 252 combinations through 6,552 ticks, including restored execution and saved-report verification. The first integration retained 196 mixed-button differences: those holds can reject every explicit button link, but still enter the original prelude and its seeded fallback. Keeping that dispatcher active resolves the differences. A selected Car clip on these seeded fallback paths does not establish a dedicated mixed-button Car command. The separate single-button panel matched 408/408, and the preceding selected-playback panel retained 220/220; their reports remain separate.
