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

### Timing and follow-ups

- Air pushblock takes 415 → 417 → 418 on 27 in the mirror and 26 against Filia. Holding down-back at landing takes 372 → 389 on 67 or 68 respectively.
- A first-airborne LP cancels through 134 → 158 → 157 on 9. The grab begins on 16 and deals 1,000 damage in five hits. The back throw cancels through 120 → 145 → 147 on 5, grabs on 12 and deals 1,150 in six hits.
- The two Snap Out trials take 166 → 216 → 219 and 167 → 218 → 219 on 7. Each lands one hit for zero damage. These point trials do not switch reserves.
- Standing MK selects 124 → 54, 55 or 56 → 65 on 32 for forward, neutral or backward jump. It launches on 36. Two forward taps during retreat take 39 → 33 → 36 on 14. A two-punch cancel after LP takes 120 → 34 → 36 or 120 → 35 → 39 on 5.
- After George, the earlier quarter-circle-back LK in `select-teleport-16` produces no teleport in either implementation. The later `select-teleport-20` goes 194 → 183 → 186 on 21. Both land George for 650 damage.
- Two post-roll inputs start from prepared 266 and enter 444 → 447 on tick 0. Down selects 442 → 21 at 39. Two punches select 440 → 36 at the same time. These tests cover input selection from recovery, with no claim to have earned that state from neutral.

The windows are finite. In particular the victim can still be recovering at the end of the throw and snap trials, and the post-roll dash has not yet reached Stand at tick 99. A selected destination does not establish every incoming condition or every move-to-move transition. The [airborne projectile controls](peacock-outcomes.md) and [projectile guide](parasoul-peacock-projectiles.md) describe additional checks and their limits.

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
~~~

The child test uses the corresponding `peacock-moves-test` executable. The measured snapshot is in `$p`. A regular build containing both the dump tool and this executable can instead use `--build` alone.
