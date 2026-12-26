# Parasoul first-pass command audit

W52 `3873f44c` agrees with the original on **2,440 distinct point inputs across 390,913 ticks**, with zero differences after restoring the host. The original reached 2,294 requested outcomes. The remaining 146 inputs agree frame for frame and retain their notes. Only mirrors and Filia are in scope.

W53 `ddd61772` reproduced these totals after the launch and held-walk changes. The reports use the same paths below with `53` in place of `52`. The combined run checked the 49 repeated selector samples, 256 guard scans and 16 double-jump probes separately. The W53 [resource comparison](parasoul-resources.md) also matched 216 inputs over 38,056 ticks. The [held entrance button tests](roster-intro-choices.md) report a separate W53 issue before gameplay begins. Selected intro playback and pre-round button choice are different tests.

## Measured inputs

The [audit](../tests/parasoul_transition_audit_test.py) checks the simulator digest, input digests, disjoint IDs, complete public traces and restoration. Each folder below is relative to `build`. Here `$p` means `build/agent-coverage/p16/ps`.

| Source | Cases | Confirmed | Equal notes | Ticks |
|---|---:|---:|---:|---:|
| `roster-full52` | 1,360 | 1,300 | 60 | 215,880 |
| `roster-first52/point` | 88 | 48 | 40 | 17,576 |
| `roster-first52/corners` | 8 | 8 | 0 | 1,144 |
| `roster-recovery52` | 192 | 192 | 0 | 18,112 |
| `$p/prior-w52` | 120 | 120 | 0 | 21,440 |
| `$p/final-w52` | 192 | 182 | 10 | 38,761 |
| `$p/contacts-w52` | 384 | 356 | 28 | 62,368 |
| `$p/transition-w52` | 96 | 88 | 8 | 15,632 |
| **Total** | **2,440** | **2,294** | **146** | **390,913** |

The [earlier supplemental controls](parasoul-outcomes.md) independently exercise the surveyed misses and do not change their grades. [Follow-ups and contacts](parasoul-followups.md) cover attack selection during hitstop, launch, takeoff, guards, cancels, counter hits, attack reach, negative edges, OTG hits and player-controlled recovery after an actual sweep. The seeded recovery set starts at a selected source and supplies only the prerequisite condition. It covers both burst types and four kinds of tech in both directions, face-up and face-down. It does not verify earning every recovery state from neutral.

## What the 81 destinations mean

The installed table has 568 point moves, 3,182 root records, 13,943 input links and 1,938 state links. The 69 child tables add 163 moves and 88 state links. The original point inventory grouped input links by their 150 destination moves. It named 69 destinations as explicit test targets. The remaining **81 destinations** have **2,053 incoming input links**. They include hidden dispatchers and routes that belong to teams or entrances. They are not 81 missing attacks.

[The selector observer](../scripts/parasoul_transition_audit.py) reads the point's move immediately after each native scan in `_Trial.select`, including rescans on the same tick. It uses the existing `0049876D..00498AB1` and `00499EF5..0049A1EC` paths and the selected definition at actor offset `+2EC`. A point observation requires a source and destination with an installed input link. The host is compared on both actors' public fields and on restored playback. Internal selector paths are original-side evidence. They do not certify the host's internal path or distinguish all predicates that share a source and destination.

| Group | Destinations | Incoming links | Evidence |
|---|---:|---:|---|
| Movement | 16 | 144 | Fifteen original selections. The ordinary double-jump input is denied. |
| Normal dispatcher | 1 | 219 | Ground and air scans visit 110 before choosing the normal. |
| Ground follow-ups | 5 | 7 | Second kicks 116 and 120, rapid toss links 190–192. |
| Air follow-ups | 14 | 59 | Float release 139, bounce 144–148 and air toss 151–158. |
| Kara or Snap Out | 4 | 59 | 163, 175, 226 and 228 selected with timing controls. |
| Defense | 10 | 274 | Nine original selections from listed input sources. Crouch stun 419 is displayed via a different source. |
| Recovery and burst | 18 | 734 | Original scans select 436–437 and 454–469 from their prepared sources. |
| Assist dispatcher | 1 | 1 | Named action 74 takes 504 → 218 → 219. |
| Teams | 9 | 550 | Tag 505–506, assist buttons 516–518, Alpha Counter 523 and reserve supers 525, 527 and 529. |
| Entrances | 3 | 6 | 562, 564 and 566 belong to the separate pre-round choice path. |
| **Total** | **81** | **2,053** | **66 point selectors, 10 team selectors, one denied action, one displayed reaction, three entrance choices** |

The generated `residual.jsonl` contains the 81 IDs, incoming counts, predecessor sets, sample IDs and representative input ordinals. The point set directly observes 72 distinct source/destination pairs reaching 66 destinations. Representative links can have several candidate ordinals. No count of tested ordinals is inferred. The original review is preserved.

The 96 new cases are 12 eight-way families covering mirrors, Filia, both player slots and both facings. In addition, 49 already-counted cases were sampled at P1 right against Filia. These cover nine survey inputs, three extra point probes, 19 follow-ups and 18 recovery paths. Their 7,055 ticks were regenerated in the original and compared with the prior stored frames and the W52 host in both execution orders. The initial replay used W51 survey and point inputs while the new broad reports were running. All 49 input and original digests were checked again against W52. No extra trials are counted for sampling.

## Selector findings

- **Kara timing.** The earlier `first-kara-back` case presses Back with the second button. It displays 165 and captures the victim. Its original selector actually goes 112 → 164 → 165. Holding Back with the first jab in `first-back-at-start` selects 112 → 163 → 165 on tick 5. Capture occurs at 12, life falls to 14,600, and the attacker turns on tick 116. The victim is still recovering when this stream ends. The old case and grade are retained.
- **Snap Out.** Back charge followed by down, down-forward and forward with MP or HP selects 211 or 212 on tick 53. Adding the matching kick on 54 takes 226 or 228 and immediately enters 229. Contact on 109 records one hit and no damage. The victim enters 356 in mirrors or 323 against Filia. The attacker returns to Stand on 153, and both are standing by the end. The isolated adapter reuses the native on-hit predicate and the existing [flame manager](../scripts/roster_spawn_contacts.py) for child 66. Egret-only predicates require a projectile index, so the observer uses a private point view with no child number. The first 109 frames against Filia agree with the earlier stopped reference. This point test has no reserve replacement.
- **Dash and tech.** Backdash into two forward taps selects 38 → 33 → 36 at 14. LP followed by simultaneous MP and HP selects 112 → 34 → 36 at 5, or 112 → 35 → 38 with Back. After a prepared 276 → 454 → 457 roll, down on 40 selects 452 → 21. Two punches at the same tick take 450 → 36.
- **Launcher.** After c.HP, forward, neutral and backward jump inputs select 53, 54 and 55 respectively at 31. All three first display 64. The after-launch branches diverge at 35.
- **Double jump.** All 42 input links to 66 require local 7C above zero. The eight regular trials provide a second upward edge on 14 and retain the original miss. Local 7C is zero during those scans. In 16 additional selector-only checks, forcing one available jump makes 69 → 66 succeed. The default zero does not. The forced ability is a control for the predicate and carries no gameplay credit.
- **Crouch stun.** A grounded jab into crouch guard gives 398 → 415 → 416 → 419. Air guard against HP followed by down-back instead lands through 381 → 382 → 399 on 45 in the mirror or 51 against Filia. The incoming input links to 419 come from 425 or 426. In both, ordinal 8 requires grounded status, a block event and down. Earlier ordinal 6 accepts that same block event in any direction and selects 424. The original chose 424 on all 48 ties in 256 isolated guard scans. With the event clear and grounded status set it chose 381. The priority checks use controlled actor slots and are excluded from the paired combat count.

## Scope for signoff

The new [live guard-switch panel](parasoul-live-stunts.md) earns blockstun from a real jab before requesting Stunt Double. Common W57 `887b0298` matches 48 ordinary and 32 late full replays, including visible point moves and poses, with an independent original camera. A separate 128-decision panel proves the corrected guard-counter deadline and hitstop boundary against unchanged original files. All three offline validators and the dedicated `parasoul-counter-deadline` CTest passed. These W57 panels left full continuations for their last three deadline inputs open. The historical W53 point inventory above retains its own build identity.

The later c58 candidate `7310c5c0` matches 64 full standing/crouching
continuations for requests on ticks 33 and 34 over 5,024 ticks. Its original
stage availability publisher removes the former fixture's spurious second
TagOut, and its integer entrance-origin correction resolves the measured
crouching difference. The full native/host and restoration validator passed
in `build/agent-parasoul/full64-c58`. Tick 35's ordinary-tag selection and its
later complete two-actor timeline remain separate. The continuing
[Parasoul acceptance ledger](parasoul-full-acceptance.md) records those team,
move and presentation requirements.

The W52 point reports have no outstanding measured frame or rollback differences. Separate W52 team reports verify 64 selectors, 132 named action starts, eight outgoing tags, 12 reserve supers, 48 Stunt Double controls and 372 reserve cases. Twelve reserve attempts agree without the requested action. These reports cover their recorded spans only. A seeded guard switch does not prove the complete sequence from a real match into a switched team.

Resource evidence includes the charge and release boundaries, the 98/99/100 Motor Brigade controls, six successive bike impacts and the combo reset after an earlier s.HP. The W52 pre-contact meter report supplies 64 Parasoul inputs, two team readings per tick over ten ticks each. Separate [projectile checks](parasoul-peacock-projectiles.md) cover particular tears, attachments and camera positions. The [resource harness](../scripts/parasoul_resources.py) separately checks concurrent tear rotation, shot and Egret lockouts, charge thresholds and both team meters. Those checks are outside the point total. Continuous resources across all move pairs, every spawn timing and complete collision-box histories remain outside this sample.

The 12 intro playback trials start at already selected clips. The point audit deliberately leaves pre-round selection separate. Likewise it does not claim all 13,943 input links, every route between the 568 moves, all legal input histories, presentation or any additional opponent.

## Reproduction

Use the existing per-build reports and unchanged original caches. Run from the repository root. Generate the follow-up and contact inputs as described in [the controls guide](parasoul-followups.md). Use a fresh directory for the transition run. The optional selector checks use one x86 worker. Omit `--native-selector` for an offline verification.

~~~powershell
$p = 'build/agent-coverage/p16/ps'
$q = 'build/agent-coverage/p10'
python -B scripts/roster_native.py --build build/roster-w52 --jobs 1 --fast --cases "$q/parasoul-extra.jsonl" --cache "$q/cache" --out "$p/prior-w52"
python -B tests/parasoul_outcomes_test.py --baseline build/roster-full31/parasoul/inputs.jsonl --reports "$p/prior-w52" --cache "$q/cache" --survey build/roster-full52 --links "$p/prior-w52/survey-links.json"
python -B scripts/parasoul_transition_audit.py --build build/roster-w52 --base build/roster-full52 --point build/roster-first52/point --recovery build/roster-recovery52 --followups "$p/final-w52" --point-cache build/agent-coverage/p16/reference --supplement "$p/reference" --out "$p/replay-w52"
python -B tests/parasoul_transition_audit_test.py --build build/roster-w52 --reports "$p/replay-w52" --teams build/roster-first52 --review build/roster-first50/review --out "$p/replay-w52/residual.jsonl" --native-selector --campaign build/roster-full52 build/roster-first52/point build/roster-first52/corners build/roster-recovery52 "$p/prior-w52" "$p/final-w52" "$p/contacts-w52"
~~~

The measured files are in `$p/transition-w52`. The example uses `$p/replay-w52` to avoid overwriting them. The W50 review supplies the installed link ordinals. Its extractor and data hashes must match the build under test.
