# Native verification of the W37 combat queue

The frozen W37 run had 774 open inputs. Of these, 622 had a gameplay difference and 152 matched up to an incomplete original reference. Another 24 of the 622 also ran out of original observations after their first difference. The two sets together contained 176 incomplete originals. The [gameplay ledger](../CHARACTER_PARITY.md) counts each input once.

## Result on the frozen inputs

W40 (`a168f0f9`) closed all 774 cases. The 17-fighter comparison matched 19,544 replays over 3,074,736 frames. Filia matched a further 622 over 99,792 frames. Together these cover **20,166 complete combat replays and 3,174,528 frames**. The audit found no lost W37 matches or changed prefixes. Of 1,152 refreshed original traces, 564 stayed identical, 412 changed within a checked mechanism and 176 extended the earlier prefix. The other 18,392 reused their earlier measurements.

| Fighter | Open on W37 | Reference gains | Host gains | Additional original frames |
| --- | ---: | ---: | ---: | ---: |
| Umbrella | 24 | 0 | 24 | 1,784 |
| Cerebella | 40 | 16 | 24 | 1,776 |
| Ms. Fortune | 72 | 28 | 44 | 0 |
| Painwheel | 92 | 40 | 52 | 0 |
| Valentine | 112 | 0 | 112 | 6,168 |
| Double | 28 | 0 | 28 | 0 |
| Big Band | 68 | 0 | 68 | 392 |
| Eliza | 144 | 40 | 104 | 15,184 |
| Beowulf | 60 | 8 | 52 | 1,936 |
| Robo-Fortune | 40 | 40 | 0 | 0 |
| Annie | 28 | 16 | 12 | 0 |
| Black Dahlia | 16 | 8 | 8 | 0 |
| Marie | 50 | 0 | 50 | 0 |
| **Total** | **774** | **196** | **578** | **27,240** |

Parasoul, Peacock, Squigly and Fukua retained all earlier matches. The 17-fighter action survey recorded 18,283 successful requests, 1,225 original action misses and 36 missing positive meter controls. Only complete matching replays can carry those annotations into the gameplay totals. The remaining first-pass requirements include team contacts, introductions and individual resources.

[Valentine’s Operation](roster-operation.md) closed the last 24 incomplete references. The original helper takes the victim on tick 66, supplies the hurt boxes on tick 119 and releases on its own clock. The owner reclaims the victim and starts the 25-tick pause. W41 also checks eight separate 1,500-tick replays through the cinematic, release and recovery. All 12,000 frames and restored runs match. The extended streams overlap the 317-tick combat cases and are excluded from the totals above.

## Reproduce the comparison

Use the same Visual Studio x64 Release configuration and the locally supplied game installation. Run the following commands from the repository root. Choose a fresh output directory and replace `build/roster-w40` with the build being tested for subsequent revisions. The 17-character survey is separate from [Filia's 622 combat inputs](filia-comparison.md).

```powershell
$build = 'build/roster-w40'
$reports = 'build/roster-full40'
python -B scripts/roster_native.py --fast --jobs 4 --resume --batch 288 --cases build/agent-coverage/p10/all.jsonl --build $build --out $reports
python -B scripts/roster_native_audit.py --baseline build/roster-full37 --previous build/roster-w37 --reports $reports --build $build --out build/roster-native40.json
python -B tests/roster_record_timing_test.py --reports $reports --build $build
python -B scripts/roster_status.py --inventory build/agent-coverage/extended $reports
python -B scripts/roster_gaps.py --inventory build/agent-coverage/extended --reports $reports
python -B scripts/roster_open.py --reports $reports --build $build
```

The first command retains the original survey's exit codes. Check for execution errors before interpreting any counts. A difference returns 1. Incomplete references or survey annotations can return 2. The audit fails on a changed input, truncated reference, changed previously stopped prefix, unrecognized correction, execution error, lost match or rollback difference. Each `--character` audit checks the same pins as the combined run.

The [extended runner](../scripts/roster_native.py) installs the extra scene handlers in both parent and child processes. Each active module contributes its digest to the cache key. A new measurement is a replay from the initial state. The host contributes no values to the original. The [comparison audit](../scripts/roster_native_audit.py) checks the [frozen W37 identities](../scripts/roster_w37.json) for inputs, grades and ordered decompressed original observations. It also compares the W37 trace executable with each refreshed reference in both ordinary and restored execution. A **reference gain** occurs when that earlier executable already agrees with the complete corrected trace. A **host gain** requires the new executable and can include changes to the trace observer. Each fully resolved case counts once.

## What changed

* **Point spacing.** The original measures the signed distance between near edges of the two push boxes. The old fixture supplied absolute origin distance. The [native scan](../scripts/roster_incoming_gap.py) uses both actors' facing, scale, integer origins and pose geometry. It executes `004981D0..004983DA` against isolated scratch actors. The inventory test checks all direct incoming scripts, including tick and record variants. Valentine's crossing attacks read the same operand. Their immediate markers must run during held records. Her Flatline finish also needs the [last-hit helper and point contact predicate](../scripts/roster_flatline.py).
* **Damage and hitstop.** [Ms. Fortune's life settlement](roster-life-settlement.md) occurs before the next record. [Painwheel's recovery](../scripts/roster_combo_recovery.py) invokes the original combo reset on the marked Stand or DoubleJumpFall record. The fourth strike of the two tested chains therefore uses the fresh damage scale. The [pending motion checks](roster-roll-motion.md) cover both axes. Marie's aerial strikes raise a mirror opponent and lower Filia to the same target height. The first hitstop scan consumes the displacement once.
* **Captures.** [Special captures](roster-special-capture.md) now include Umbrella's heavy kick, Beowulf's RushGrab and Eliza's Super Lunge. [Big Band's zero selector](roster-zero-release.md) releases without selecting another victim pose. The shared grab update carries the submitted displacement before floor clipping, reads the final attachment selector after immediate records and retains world-coordinate precision. A carried, spent descriptor cannot strike again on a new pose. The observer also recognizes a fresh contact when an immediate self-link resets the move's counter and the independently recorded hit or block total increments.
* **Camera and walls.** [Airborne throws](../scripts/roster_air_camera.py), [ground throws, Timpani and flight](roster-move-camera.md), [Rush Hour](roster-rush-camera.md) and [Robo-Fortune's wall impact](roster-robo-wall.md) use the original camera and wall routines for their covered states. Clipping and the saved camera focus are separate inputs.
* **Actors and categories.** [Cerecopter, Twirl and Sekhmet](roster-action-categories.md) run the original category operations. Eliza's owner takes the summon cost. Her successful heavy axe contact creates the blood helper. [Ms. Fortune's head](roster-head-setup.md) is present before the first sampled input on the 56 declared bowl, recall and Headsplosion trials. That correction is scoped to these sequences. Other head interactions remain independent work.
* **Meter and recovery.** An immediate marker can increase team meter and enable a command on the same input. The original enters Big Band's Timpani at 100 and Cerebella's Arm Skip and Double's Rush Hour at 101.5 after starting with 99. The comparison retains the below-meter intent annotations on full matches. Rollback also covers sampled opponent categories and Double's stored camera values.

The comparison covers the supplied input inventory, including mirror matches and Filia in both player slots and both directions. A complete combat survey alone does not establish the wider team, intro, inventory or cross-matchup requirements.
