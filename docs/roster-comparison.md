# Roster verification

## Gameplay and survey intent

The gameplay ledger compares what the original actually did. Every input remains in the denominator. A gameplay match requires a complete original, every observed field equal with the existing precision checks, and identical restored playback. A short original remains incomplete. Any earlier frame or rollback difference takes priority.

The survey also asks whether a specific action occurred. Some original inputs miss the requested action. Others lack a successful paired meter control. If the full gameplay replay matches, those labels go to `build/roster-outcomes.json` as notes. They do not appear in the active queue at `build/roster-issues.json`. A matched replay of a missed attack gives no evidence that its intended hit was exercised.

On W35, 1,029 complete matching inputs missed the intended action in the original. These included 212 requests for rejection below the expected starting meter. Another 68 complete matches lacked a successful paired meter control. All 1,097 remain in the measured population. This left 1,210 frame differences and 148 incomplete references in the active queue. The 1,210 included 180 cases with an action miss and an actual difference. They remained open until the frame differences were resolved.

The per-case annotation file records the character, input ID, survey status, reason, checked frame count and trace digest. Rebuilding it from a later report can add notes for previously differing inputs that now match.

The immutable per-input reports and [W31 audit](roster-combat-results.md) preserve the stricter action requirements. The comparator can return a nonzero exit code for those labels even when every gameplay trace matches. Check the [gameplay index](roster-open.md) for the active work.

[Character parity](../CHARACTER_PARITY.md) records first-pass status. [The inventory](roster-inventory.md) describes inputs, and [the original reference](roster-reference.md) describes the measured fields. These scripts require the installed game and the local archive. They read the original executable offline and write to the project build tree.

## Extended native comparison

Use [the native comparison guide](roster-native.md) for the W37 baseline of 774 open cases and later builds. The extended runner uses the historical comparator, preserves the old reference banks and remeasures affected inputs in separate banks. The audit also runs the earlier host against each revised measurement to separate fixture corrections from gameplay changes.

## Build and run

Use the Release build in this checkout from a Visual Studio x64 developer shell. The old executable in `build/filia-parity` predates the position and team input formats.

```powershell
cmake --build build/parity-release --parallel 2 --target skullgirls-foit-dump filia-trace filia-intro-trace
python -B scripts/verify-filia.py --build build/parity-release --out build/filia-parity/roster-baseline --jobs 3
python -B tests/roster_compare_test.py
python -B tests/roster_entities_test.py --dump build/parity-release/skullgirls-foit-dump.exe
python -B tests/roster_projectiles_test.py --dump build/parity-release/skullgirls-foit-dump.exe
python -B tests/roster_contacts_test.py --dump build/parity-release/skullgirls-foit-dump.exe
python -B tests/roster_simultaneous_test.py
python -B tests/roster_status_test.py
python -B tests/roster_original.py
python -B tests/roster_cerebella_reference_test.py
python -B tests/roster_gregor_trade_test.py
python -B tests/roster_meter_trace_test.py
python -B tests/roster_regression.py
python -B scripts/roster_inventory.py --dump build/parity-release/skullgirls-foit-dump.exe --inputs
python -B scripts/roster_native.py --fast --jobs 3 --out build/roster-results
python -B scripts/roster_team.py
python -B scripts/roster_named_assists.py
python -B scripts/roster_meter_audit.py
python -B scripts/roster_meter_trace.py --build build/parity-release
python -B scripts/roster_trades.py --build build/parity-release
python -B scripts/verify-peacock-projectiles.py --build build/parity-release
python -B scripts/roster_hunger.py --build build/parity-release
python -B scripts/roster_hunger_actions.py --build build/parity-release
python -B scripts/roster_umbrella_intro.py --build build/parity-release
```

Omitting `--character` processes all 17 fighters in order. Repeat it for a smaller queue. Each batch starts an uninterrupted practice runner and an independent reverse-order runner. The second saves simulation and input history one third of the way through each case, predicts six ticks, restores the saved state and continues with the requested inputs. The comparison checks every observer field and the existing netplay checksum on both host replays. A successful restore is a local determinism check. It does not establish network synchronization.

For an interrupted roster survey, run the same command again with `--resume`. It checks the exact input bytes, validates the finished report, and checks the simulator, comparison code and reference dependencies. It retries execution errors, restarts an unfinished character using its cached original traces and preserves the nonzero exit code for any remaining differences. Omit this flag to replay the entire host survey. A simulator change always requests a new replay.

`--fast` uses the same x86 game image with a mapped scratch region and a watchdog. A failed run gets a clean instruction-counted retry. Repeated execution errors fail the report and are never cached. A partial trace ending at an unsupported transition cannot pass. To reproduce with instruction counting from the start, omit `--fast`.

## Replay a discrepancy

```powershell
python -B scripts/compare-roster.py --fast --character parasoul --filter 'forward-tech[.]throw' --out build/roster-focus
python -B scripts/compare-roster.py --fast --cases build/roster-results/parasoul/inputs.jsonl --category block --out build/roster-block
```

Use a different output folder for filtered runs. Each fighter folder contains the exact submitted `inputs.jsonl`, a provisional `progress.json` and, after dependency and meter-control checks, `report.json`. The first difference records the original frame, the host frame, changed fields and up to nine input samples. Ticks start at zero. Compare in absolute P1, P2 order even when testing P2. The directions on the two slots are opposite. The last letter of the case ID refers to P1.

The reference cache lives in `build/.roster-reference`. Each input is keyed by its canonical JSON and stored as compressed JSON under the dependency digest. The dependency set includes the executable, archive, static exporter, original replay code, Python version, Unicorn and PE reader. The host binary is hashed separately. The report records the bank used by each case. Character-specific dependencies include the random command conditions, move categories, audited visual child checks and Umbrella's capture viewport. A prior trace is reused only if the new adapter does not affect that path. For example, the four extra point-name hashes affect linked actors and require new capture measurements. Use `--fresh` to regenerate.

## Reading the counts

- A match requires reaching the intended move in the requested player slot and identical checked fields for the whole input. A rejection also requires a successful otherwise identical control at the declared higher meter value. By default the difference is one unit.
- A hit or block must occur after the target starts and have the intended guard outcome. A missed attack must have no contact. A throw must capture, release and damage. A tech requires a held victim, the victim's LP+LK escape input during capture, the requested ThrowTeched move on release and unchanged life. Peacock's ground and air techs and Umbrella's ground tech can release before a hit is awarded. Parasoul's throw records already credit a hit on capture. The numeric count must agree with the original in either case. A chain must show the source contact before the requested follow-up.
- A different frame or failed rollback counts as a failure, including differences before an unsupported step. An execution error also counts as a failure. Unreached and unsupported cases are open. Only completed cases with the expected outcome can pass.
- A move-selection check alone does not prove all of its consequences. Separate projectile, hunger, intro and team probes have different endpoints. Some overlap the combat streams. Report them separately.

The comparison exits with 0 on complete success, 1 on differences or errors, and 2 on incomplete coverage alone. The status script checks exact inventory and report inputs before refreshing the table. It accepts several results folders in priority order. It cannot promote an unfinished fighter.

The paired worker installs the [original replay adapters](roster-reference.md#paired-practice-cases)
followed by the [spawned actor handlers](roster-spawn-scene.md).
The reference key includes the applicable modules and their dependencies. If an older
replay stopped at a newly handled request, the runner replays that input from tick
zero. A complete older input can be reused when the new path could never run.
The [reference audit](roster-extension-results.md) compares the previously observed
prefixes field by field on the same Windows executable. It lists newly exposed
failures separately from regressions of previously passing cases.

```powershell
python -B scripts/roster_status.py --inventory build/roster-inventory build/roster-results
python -B scripts/roster_gaps.py --inventory build/roster-inventory --reports build/roster-results
```

Keep a stable exporter and worker source during a long sweep. The initial and
extended surveys in `build/roster-full21` and `build/roster-extended` both use
trace `49669b5e`. Their comparison isolates changes in original coverage.
The next run in `build/roster-full22` uses `7c081458` and the additional contact
and projectile branches. The baseline in `build/roster-full24` uses the same
original inputs with trace `643de77a` and the sweep recovery fix. The frozen
exporter and trace are in `build/roster-w24`.
The [spawn audit](roster-spawn-results.md) compares that baseline to
`build/roster-spawns` on the same Windows executables. Keep both reports
and their original cache banks for the audit.
The [spawned-object audit](roster-spawn-repairs.md) compares Preview 9
to the frozen W31 trace, `b05a9b5a`. It used [six corrections](roster-spawn-regression.md)
to the native replay. Keep `build/roster-full31`, `build/roster-w31` and
the original cache banks intact. The [combat audit](roster-combat-results.md)
uses those 19,544 inputs and protects the 16,177 passes from W31.

### Working from W31

The executable and exporter for the current comparison are in
`build/roster-w37`. For a new build use a fresh trace directory and output
path. Exporting the original survey keeps its player assignments, input
streams, expected actions and meter controls. Use `--scope open` on the
export and audit for the 3,367 open cases and 228 additional controls.
Use the full selection before refreshing the ledger.

```powershell
python -B scripts/roster_combat_delta.py --scope full --export build/roster-p10-dev/all.jsonl
python -B scripts/compare-roster.py --fast --resume --jobs 3 --build build/roster-w37 --batch 288 --cases build/roster-p10-dev/all.jsonl --out build/roster-full37
python -B scripts/roster_combat_delta.py --after build/roster-full37 --build build/roster-w37 --allow-point-release --out docs/roster-combat-results.md --details build/roster-p10-dev/delta37.jsonl
```

The comparator returns 1 when frame differences remain. The audit rejects a
lost pass, an earlier or new difference, an input change, an altered outcome
rule or a rollback difference. The default requires the same original
observations. The optional `--allow-point-release` check pins all 72
[revised throw timelines](roster-point-release.md) and requires 232
unchanged controls. Never use a partial survey to replace the full reports.

### Regression checks

```powershell
python -B tests/roster_combat_delta_test.py
python -B tests/roster_point_release_test.py
python -B tests/roster_contact_timing_test.py --reports build/roster-full37 --build build/roster-w37
python -B tests/roster_record_timing_test.py --reports build/roster-full37 --build build/roster-w37
python -B tests/roster_descriptor_test.py --reports build/roster-full31 --build build/roster-w37
python -B tests/roster_parasoul_spawn_test.py --reports build/roster-full37
python -B tests/roster_spawn_impacts_test.py --reports build/roster-full37 --build build/roster-w37
python -B tests/roster_spawn_captures_test.py --reports build/roster-full37
python -B tests/roster_helper_trace_test.py --reports build/roster-full37 --binary build/roster-w37/filia-trace.exe
python -B tests/roster_regression.py --build build/roster-w37 --out build/roster-regression37
python -B tests/roster_simultaneous_test.py --reports build/roster-full37
python -B tests/roster_brigade_recovery_test.py --reports build/roster-full37
python -B tests/roster_projectile_impact_test.py --reports build/roster-full37 --build build/roster-w37
```

The [contact timing test](roster-point-timing.md) requires complete matches.
The [record timing test](roster-record-timing.md) checks complete comparisons
and separately checks the incomplete Umbrella capture prefixes.
The [descriptor test](roster-umbrella-contacts.md) grades the contact window
and reports whole inputs separately. Pass `--require-full` to fail on any
unmatched whole input. The [extra Parasoul checks](parasoul-outcomes.md)
and [extra Peacock checks](peacock-outcomes.md) use different input streams and separate caches.

### Refreshing the survey

```powershell
python -B scripts/roster_status.py --inventory build/agent-coverage/extended build/roster-full37
python -B scripts/roster_gaps.py --inventory build/agent-coverage/extended --reports build/roster-full37
python -B scripts/roster_open.py --reports build/roster-full37 --build build/roster-w37
```

The [first-difference index](roster-open.md) requires all 17 reports and
checks the simulator hash. The ledger lists gameplay differences and incomplete
originals separately. The survey annotations preserve the original reasons.
Filia's 622 comparisons and the additional tests have their own reports.

### Historical audits

Earlier audit reports rely on the frozen executables and the scripts at
their original revisions. They are separate from the current run.

~~~powershell
python -B scripts/roster_spawn_audit.py --before build/roster-full24 --after build/roster-spawns --out docs/roster-spawn-results.md
python -B scripts/roster_reference_delta.py --before build/roster-full24 --after build/roster-spawns --out docs/roster-spawn-extensions.md
python -B scripts/roster_reference_delta.py --before build/roster-full21 --after build/roster-extended --out docs/roster-extension-results.md
python -B scripts/roster_build_delta.py --before build/roster-extended --after build/roster-full24 --out docs/roster-build-results.md
~~~

## Regressions to preserve

- A hit from a spawned projectile can install the victim's first reaction during
  impact, including when the incoming script supplies the pause. Keep its source
  and facing distinct from those of the owner. The [impact checks](../tests/roster_projectile_impact_test.py)
  verify each damaging contact, pause and recovery against the paired original.
- Peacock's stationary s.HP attempt at gap 1300 hits after the punch. It remains
  an unreached miss in the survey. The focused suite requires a hit at gap 1400
  and a miss at 1300 when the opponent jumps on tick 36. Both controls run
  against Peacock and Filia in both slots and physical orientations.

- Parasoul's forward jab on tick 4 hits on tick 11 at a 95-unit gap. The hurt record must already be installed while the two fighters are frozen. Her backdash keeps residual horizontal speed through the transition to Stand. Both fixtures use the scripted player's own movement data. Sprite numbers alone cannot identify a Filia movement.
- Parasoul's descending back LK crosses Filia on tick 28. With horizontal input held, TurnStanding changes direction and selects WalkBack on tick 29. A visible turn pose would lose the first 4.5 units. The mirror crosses one tick later. See the [measured control inputs](roster-reference.md) for the separate neutral and reverse probes.
- Parasoul's jumping MK passes through the Float script on an immediate record. Before the dive, the script limits downward speed. Its final threat marker remains visible to guard checks for one more update. All eight ordinary jumping MK block attempts missed the requested block in the original, so those requests cannot pass by agreeing on the guard pose.
- On a downwards floor bounce, vertical velocity by itself cannot choose the victim's entry. At tick 26 Parasoul's back HK sets mode 2 and reaction 7 before the victim enters airborne hitstop. Both the mirror and Filia display the hitstop pose before the bounce. Check Annie's forward HP and Painwheel's crouching HP for the same forced airborne entry.
- Peacock's heavy teleport leaves the previous facing intact until TurnStanding runs. The throw escape comparison includes negative sprite heights allowed by the ground offset. The air grab checks the release sprite with the victim's preceding scale on tick 86.
- The ground throw captures on tick 11. A tech on tick 24 succeeds and tick 25 is late. Air capture starts on tick 19, with the last tech at tick 32. The controller and victim have distinct clocks. Shoulder is a named point on the captured sprite. Include the 64-unit stage floor when rounding the attachment position to single precision.
- The delayed jump over a crouching opponent puts the actors 158 units apart initially. Standing direction and relative direction must be compared before updating the displayed facing. An earlier wider setup may never cross and remains in the main suite.
- During Peacock's double jump an authored value of 1 replaces the rise velocity even while mode 4 suspends displacement. The dash lockout can also expire on an immediate marker. The airborne dash tests check both double taps and the two-punch input.
- Starting one unit short of a super does not always reject it. At 99, Parasoul's standing light kick and Peacock's Bang markers can cross the meter threshold before the next command scan. The short, gain, zero and threshold probes check these paths separately. Keep the attempted one-unit rejection in the broad report as an unreached outcome where it actually enters the super.
- Umbrella's immediate setup creates two persistent children before the first Stand record. A neutral opening displays pose 2 with three ticks left. The original consumes just one visible tick. The same check applies to the other characters that enter through a creation marker.
- At tick 39 of Cerebella's back jump the rise leads to a fall loop whose own immediate record can take the second fall link. Painwheel's left dash applies one horizontal sign change. Ms. Fortune's standing recovery preserves residual dash speed for three ground-drag steps. Valentine's retreat continues after touching the floor.
- Cerebella's SuperThrow uses a capture descriptor but emits no guard threat. The defender continues walking backward until the capture on tick 45. The [independent fixture](../tests/roster_cerebella_reference_test.py) checks the original threat, overlap and child request. The Windows character test checks that the effect appears.
- On the first tick of a trade, both outgoing attack records must survive until both contacts have been processed. The receiver's active Crouching category can still be set after the player releases down. Keep the first-contact diagnostics separate from full trade recovery.
- Parasoul's airborne guard keeps the last falling record and rounds X at the actual floor intersection. When one tick of air stun remains at the first supported update, the landing link can clear the pending recoil. Filia's corresponding landing has two startup poses.
- The attack's final record can enter a movement branch and consume several immediate records before a single pose appears. Preserve the original support sample even when the attack's ground offset is cleared. Marie's jumping MP at tick 49 and Squigly's jumping MK at tick 51 still display the fall. The landing appears one tick later. Painwheel's crouching LP writes its local offset before Crouch takes over on tick 32 of the whiff.
- Annie, Double, Black Dahlia and Squigly keep the previous walk velocity during crouch entry. The ground script clears vertical speed and selects horizontal friction. At tick 5 of Annie's right-facing Sagan Beam input the original X is 1,493.5 with velocity −1. This early agreement does not establish the beam's child behavior.
- Marie's backdash combines horizontal displacement and descent before clipping at the floor. The tap and two-punch versions reach that step on ticks 13 and 11. Robo-Fortune compares integer origins when deciding which way to turn. In the wide mirror case `robofortune.vs-robofortune.p2.crouch-turn.movement.r` neither side proves the requested turn, so the case stays unreached. The delayed crossing exercises the turn in both slots and directions.
- Squigly's two stance loops check for button release on the first immediate marker. The original light Whip Stance sequence enters 169, 170 and 191 on tick 18. Light Dragon Stance enters 221, 222, 232 and 233 on tick 20. Missing child callbacks can still end the paired replay after stance release.

The [projectile probes](parasoul-peacock-projectiles.md) replay owner and child behavior separately. For the paired command fixture a stopped projectile or summon case stays unsupported even where these dedicated probes succeed.
