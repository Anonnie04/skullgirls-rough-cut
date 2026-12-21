# Verifying changes to spawned objects after Preview 9

The baseline is the 17-character combat comparison in `build/roster-spawns`, using Windows trace `643de77a`. It contains 19,544 immutable inputs with 14,865 passes. The earlier `build/roster-full24` reports identify 2,872 child requests. That selection includes 312 inputs with a mismatch before the request. Removing those would change the question.

Of the 2,872 cases, Preview 9 recorded 1,420 matches, 1,332 differences, 104 missed outcomes and 16 unsupported controls. The original reached the end of each of these 2,872 inputs. A game fix can remove a discrepancy and still leave the requested action unverified.

## Export

The exporter takes the saved inputs verbatim and keeps their original player assignment, facing direction, opponent, meter, movement history, expected move and intent. A regular expression filters IDs before the script adds required meter controls. It does not launch an emulator or the host.

```powershell
python -B scripts/roster_spawn_regression.py --scope targets --export build/spawn-checks/targets.jsonl
python -B scripts/roster_spawn_regression.py --scope differences --export build/spawn-checks/differences.jsonl
python -B scripts/roster_spawn_regression.py --scope full --export build/spawn-checks/all.jsonl
```

The first export has 2,872 inputs. The second has 1,436, including 104 additional threshold controls for the 1,332 earlier differences. The full export has all 19,544. Use `--character parasoul` or `--filter` for smaller runs. Original opponents remain limited to a mirror or Filia.

## Replay and audit

Use a new output folder for each candidate build. Keep the baseline reports and original banks intact. The following example assumes a Windows build in `build/candidate` with `filia-trace.exe` and the original, unchanged `skullgirls-foit-dump.exe`.

```powershell
python -B scripts/compare-roster.py --fast --build build/candidate --cases build/spawn-checks/targets.jsonl --character parasoul --out build/spawn-checks/trial
python -B scripts/roster_spawn_regression.py --scope targets --character parasoul --after build/spawn-checks/trial --build build/candidate --allow-tear-chain --out build/spawn-checks/parasoul.md
python -B scripts/compare-roster.py --fast --build build/candidate --cases build/spawn-checks/all.jsonl --out build/spawn-checks/all
python -B scripts/roster_spawn_regression.py --after build/spawn-checks/all --build build/candidate --allow-tear-chain --allow-weight-facing --allow-laser-tags --allow-release-stop --allow-contact-motion --allow-wall-impact --out build/spawn-checks/audit.md --details build/spawn-checks/audit.jsonl
python -B tests/roster_spawn_regression_test.py
```

An audit with no filter requires the complete roster. Filtered audits check every selected ID and its controls. They can read a larger run without attributing coverage to rows outside the selection. The optional details file lists each input digest, grade, intent, object ID, checked duration, first mismatch ticks and affected fields relative to the tested fighter.

An audit failure returns a nonzero status for a lost pass, a mismatch on a previously equal tick, a rollback or execution error, a changed input, an inconsistent grade or an unexplained reference change. An unchanged baseline still has known differences. Add `--require-clean` to return 2 when the evidence checks succeeded but a selected spawned-object case still differs. Unreached and unsupported cases remain separately graded.

### Evidence boundaries

Each correction below needs its own command-line switch. The six switches in the full example require 128 specific revised original traces. An independent read of the original banks found 28,296 ticks on these inputs, including 13,366 unchanged ticks before the first change. The 112 inputs in the child cohort also retain all 12,242 ticks measured before their W24 stops. The Big Band inputs account for the remaining 16. These numbers measure changes to the reference fixtures. They do not count host fixes.

| Audit option | Inputs | Unchanged prefix ticks | Changed ticks | Preserved W24 child ticks |
| --- | ---: | ---: | ---: | ---: |
| `--allow-tear-chain` | 8 | 1,496 | 736 | 1,408 |
| `--allow-weight-facing` | 8 | 3,368 | 1,680 | 3,296 |
| `--allow-laser-tags` | 48 | 3,512 | 6,424 | 3,280 |
| `--allow-release-stop` | 24 | 1,792 | 2,328 | 1,792 |
| `--allow-contact-motion` | 32 | 1,954 | 3,590 | 1,362 |
| `--allow-wall-impact` | 8 | 1,244 | 172 | 1,104 |
| Total | 128 | 13,366 | 14,930 | 12,242 |

* The baseline pins cover every report result and input digest, plus the ordered uncompressed original traces. Replacing data under an existing bank key invalidates the audit. For each selected child request the earlier W24 prefix is independently compared as well.
* The audit checks the chosen host binary and original dependencies. Native adapters can be registered without changing the input serialization, original trace reader, precision rules, outcome checks or control logic. The script checks the source of those functions against Preview 9. The report must match the current comparator hash.
* `--allow-tear-chain` authorizes one specific correction to the original fixture. It requires the new, pinned `roster_tear_chain.py` and independently measured full original traces for the selected `parasoul.*.rapid-l.projectile.*` cases. The Windows host does not supply these observations. The eight replays keep every earlier tick through 186. Two settled tears struck by another shot lead to separate contacts on ticks 187 and 188, after the initial hit on 176. Opponent life reaches 15,100, 14,500 and 13,900. The correction changes the last 92 ticks of each input. All other original prefixes remain protected.
* `--allow-weight-facing` is independent of the tear correction. It pins the `roster_weight_facing.py` adapter and all 631 original observations for each of the eight Peacock taunt-heavy-drop cases. The new orientation of child 39 changes the second impact at tick 420 in the mirror or 422 against Filia. All earlier observations must match. The original had already diverged from the host at tick 385.
* `--allow-laser-tags` pins the `roster_laser_tags.py` adapter and all observations of the 48 standing Robo-Fortune laser cases. A beam inherits its emitter’s tags. The first light and medium impacts occur on tick 24. The heavy impact occurs on tick 36 against Robo-Fortune or 37 against Filia. Delayed releases add 90 ticks. The replay changes 6,424 observations from these first impacts onward. The 24 air laser controls and all earlier observations still require exact equality.
* `--allow-release-stop` pins `roster_release_stop.py` and the 24 completed Umbrella grabs. On tick 76 for a ground throw or 72 for an air throw the victim’s freeze timer first reads two. Over three ticks the timer is the only changed field. The helper reaches record 45 on tick 79 or 75 respectively. These 24 corrections affect 2,328 of the 12,360 throw observations. The 48 miss and tech controls and all 1,792 earlier W24 grab observations remain identical.
* `--allow-contact-motion` pins `roster_contact_motion.py` and the 32 changed ground trips. The first frozen tick commits an upward displacement of 120 units for Annie’s heavy North Knuckle and 40 for Big Band’s crouching heavy punch. Contact and all earlier ticks remain identical. During hitstop only height changes. The full 32 replays differ on 3,590 ticks. All 1,362 earlier W24 child observations for Annie remain unchanged. The 16 Big Band inputs are outside the child cohort.
* `--allow-wall-impact` requires the pinned [same-actor wall measurement](../scripts/roster_wall_impact.py) for eight Marie air throws. The first 155 ticks in the mirror and 156 against Filia remain identical. The [native test](../tests/roster_wall_impact_test.py) verifies read and write order on each victim. The full audit also checks the 16 unchanged escape and miss controls.
* The input labels are permanent. In 220 of the 1,332 earlier differences, the original already missed the requested outcome. It accepted 172 supers below their nominal starting threshold, missed 28 requested blocks and four hits, and did not enter the requested move in 16 cases. Even an exact host replay of these 220 cannot be credited as an intended success. The separate threshold controls must still pass.

## Marie diagnostics and verification

These two investigations started on W28. Only the air throw required new original observations. The laser fix used the existing reference.

### Air throw

On W28 the eight `marie.*.air-grab.throw.*` inputs first differed at tick 155 in the mirror and 156 against Filia. In `marie.vs-marie.p1.air-grab.throw.r` the original clip routine at `0049C840` shortens the victim’s tick 154 horizontal motion from 62 to 59. The victim reaches X 2,647. The routine writes a local correction of +3 at offset `0x4c` of the temporary body. The paired fixture still reports zero in victim slot `0x13`. See `scripts/original_floor.py` in `step` and `scripts/filia_reference.py` in `advance` for the fields transferred back to the point.

The authored `Wallsplat_Fly` link reads local velocity and slot `0x13` as well as the separate edge test. In the saved mirror replay the edge test takes effect on tick 167. A separate in-memory probe copied the measured correction to the released victim after each `Wallsplat_Fly` step. All eight resulting impact poses agreed with the W28 host on the first disputed tick. All eight still had a victim stop timer of 20 in the probe and zero on the host.

The W31 measurement runs the original clip on the released actor. After the actor scan, `0058C3CC` clears the previous correction. The clip writes +3 at `0049C93F` in the right-facing mirror. On tick 155 the next link scan at `0048C082` reads +3 on that same actor. The left-facing mirror records +2. Against Filia both directions record +31 one tick later.

`Wallsplat_Impact` record zero writes 20 to the victim’s stop timer at `0048C22B` before the immediate link to `Hit_Tripped`. The next frozen update at `00499A9E` decrements it to 19. The host now publishes that scripted pause in `advance_reaction_playback`. The record clock stays at two until the first unfrozen update. All eight throws match for 1,416 ticks, with the 16 miss and escape controls retaining their previous observations.

### Heavy Gigan Laser

Eight Filia cases cover both player slots and directions with immediate and delayed releases. The W28 host records the second hit at tick 96 or 186. The saved original records it at 98 or 188. The corresponding mirror controls agree on the earlier timing.

For `marie.vs-filia.p1.s-giganlaser-h.special.r`, the native child 36 explosion uses pose 1571 at X 2,564 and floor-relative Y −30. Filia’s pose 764 misses by eight vertical units on tick 96 and six horizontal units on tick 97. The boxes overlap by three horizontal units at tick 98. The host diagnostic placed the explosion at X 2,565 and Y 34. The difference starts upstream of the impact. On tick 22, child 35 was at floor-relative Y 36.706 on the original and 41.186 on the diagnostic host. On tick 96 it was at 49.938 and 113.661 respectively.

Child 35’s `Gigan_Idle`, `Gigan_Laser_Start` and `Gigan_Laser_Loop` records all calculate a target height of 64 + 50. The host’s height difference approaches the 64-unit stage floor. The W30 host supplies world Y to those expressions and converts back to floor-relative Y when queuing child 36. The corrected explosion is at Y −30. The eight heavy-laser cases and 136 controls now match all 28,032 combat ticks, including restored play. A diagnostic still places the child at X 2,565 on tick 96, one unit to the right of the original. Further work on the child’s exact attachment position is open.

## Frozen self-check

Comparing the Preview 9 reports with themselves before registering the tear correction reproduced 3,047,496 checked ticks across the full roster. The child subset accounted for 672,396 measured ticks and preserved all 168,078 ticks of the earlier W24 prefixes. All 14,865 prior passes were retained, with zero rollback differences. These figures describe the baseline and do not claim any improvement.
