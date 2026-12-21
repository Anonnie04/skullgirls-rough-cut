# Outgoing tags, reserve actions and supers

These checks extend the [team selectors and named first-action checks](roster-comparison.md). The probes use the installed FOIT records and the pinned x86 image in the offline fixture. The opposing fighter is a mirror or Filia. The player number identifies the performing fighter. In the individual reserve probes the facing bit belongs to that fighter. Fields prefixed with `p2_` identify the defender even when the tested reserve belongs to the second team.

Use a Release build containing the expanded `filia-trace` modes and the static exporter. Each command accepts repeated `--character` arguments. The full set runs in roster order by default.

```powershell
$build = 'build/roster-w46'
$out = 'build/local-reserve'
python -B scripts/roster_tag.py --restore --build $build --out "$out/tag"
python -B scripts/roster_reserve_recovery.py --build $build --out "$out/reserve"
python -B scripts/roster_reserve_order.py --build $build --out "$out/reserve-order"
python -B scripts/roster_reserve_camera.py --build $build --out "$out/reserve-camera"
python -B scripts/roster_sequels.py --prepared --build $build --out "$out/sequels"
python -B tests/roster_reserve_test.py --dump "$build/skullgirls-foit-dump.exe" -v
python -B tests/roster_reserve_release_test.py --dump "$build/skullgirls-foit-dump.exe" -v
python -B tests/roster_reserve_order_test.py --dump "$build/skullgirls-foit-dump.exe" --previous "$out/reserve" --reports "$out/reserve-order" -v
```

Keep focused runs in separate directories. For example, `--character parasoul --filter 'p1[.]grab-68[.]r$'` selects the back throw against both eligible opponents. Each group saves a case list, an original trace cache in `.reference` and a per-fighter report. The report contains the relative reference filename, script and data hashes, simulator hash, first differences, measured tick counts and any unresolved reason. A repeat run reuses native results only when the dependency set and case list match. The native defaults use the same watchdog as the [paired combat runner](roster-native.md).

A changed sampled field, a length mismatch in a completed trace or a changed result on restored playback is a difference. The full original observation takes precedence over a survey label. If the original could only execute a prefix, the comparison checks that prefix and preserves the unsupported reason. A later unsupported step cannot erase a difference in that prefix. Host failures and actions the original did not reach stay separate. Counts cover overlapping cases and should remain separate from the combat totals.

## Outgoing tag

For each reserve slot, player assignment and physical facing, the point starts in Stand opposite a neutral mirror at distance 780. On input tick 4 the point receives the actual tag chord. The original selects `TagOut1` or `TagOut2`, then spends a visible tick in the matching `_ForReal` move. Both action and reserve number must agree. The report compares the decision tick, slot, action, shared meter and 34 successive pose and horizontal position samples. This covers the same outgoing window as the Filia controls. Incoming movement and the end of long tag exits are outside this window.

On Parasoul's right-facing first-slot tag the original pose sequence starts 2, 150, 151, 151, 156. Move 472 is immediate. The motorcycle jump reaches pose 181 at input tick 25. The first implementation skipped 470 and advanced the outgoing actor twice. On Fukua the long marker in move 443 selects hidden sprite 1. The three emitted copies of child 7 run the local Shock and Jump Out branches. The check runs each spawn initializer and original link predicate and rejects a branch that could strike, emit another child or write back to the parent.

## Grounded reserve

The dispatcher uses each distinct name in the static assist header, taking the first ordinal of any repeated alias. The practice host receives the configured label. The original x86 selector reads that ordinal through its own definition and must traverse both dispatcher records before the requested entry. Tests begin at the end of landing. The following probes have separate endpoints.

* The isolated action measures the visible poses, motion, facing, strike descriptor, eligibility, damage and immediate child requests up to departure. The first emitted child's X coordinate comes from the native integer-offset routine at 0049A320. The probe counts immediate requests. Umbrella's Bite Grab tip also needs its later owner write to exit.
* The strike controls put the friendly point behind the reserve. The opposite point sees the friendly point for facing and body separation. A correct result requires the original hit or guard, then the checked poses, positions, hitstop, reaction velocity and life must agree through first contact.
* The throw controls include ordinary forward and back grabs and LP+LK attempts on the last expected tech and first late tick. The original must capture, release and demonstrate the requested tech or unteched damage. A reserve itself cannot push the opposing point apart.

Parasoul's back grab reaches the target on tick 7. At 0049FED6 the original contact path resolves the attacking owner and reads slot 1B. At 0049FF3B it calls the scalar writer, whose store at 0049198D sets the victim's 5E to 1 for the reserve. The same ordinary point throw leaves that slot at zero. In the mirror on tick 101, support becomes true after motion, while the old slot 5 remains zero. Tick 102 updates slot 5 before scanning the floor-impact markers in moves 277 and 278. The variant checks flag 1 clear and slot 5E nonzero. These conditions change record 1 from four to five ticks and record 2 from three to four. The resulting poses are 811 on ticks 102–106 and 812 on ticks 107–110. The victim's hitstop remains zero throughout this interval.

## Longer actions and active children

The recovery runner uses 480 ticks for a named action, 120 for first strike contact and 360 for a reserve throw. A move remaining active at its limit is unresolved. The 6,004 inputs include Fukua's twelve older normal names. The early isolated selector and Fukua supplement are retained in `roster_reserve.py` and `roster_reserve_extra.py`. Their observation windows and available scene state differ from the recovery runner.

The W44 reserve bank was frozen with 4,864 matches, 936 differences, 116 unsupported results, 80 unreached actions and eight host errors. These are mutually exclusive classifications. A differing observed prefix can also have a later unsupported reason. W45 rechecked the affected inputs from the start, retaining prior controls only after validating the original dependencies, case hashes and exact input dictionaries. To reuse that specific earlier set, add `--baseline build/roster-first44/reserve`. The pinned W44 recovery script digest starts with `7af3f597`. The cache contains original observations only. Host traces and outcomes are excluded from the reuse decision.

The W45 result was 5,108 matches, 740 differences, 48 unsupported results, 100 unreached actions and eight host errors. The new original measurements include the following checks.

* A fresh Umbrella reserve starts from the installed initial tier in slot 68. The original offscreen path 532 → 534 → 535 followed by 538 → 541 → 543 → 529 retains zero. The active point's tier-three shortcut assumes a prior visit to CreatePersistentObjects, absent from this path. A former point switched to reserve needs its own state.
* When a grounded reserve throw reads viewport edges, the two points supply the position inputs to the camera. The thrower receives the native block at 00498423–00498456 before the held scan. The observed readers are Umbrella 187/188, Beowulf 332/336 and Black Dahlia 139/140. Painwheel's isolated Flight also consumes the top edge. An isolated named action has no point body clipping.
* Umbrella's tip 50 writes to slot B0 of the reserve. This branch requires disjoint attack and hurt rectangles against the isolated dummy. In a throw, child 64 is registered with its emitting move 189 even if the first visual request was 62. The first 72 pre-release samples in the earlier setup ended before that child could act. In the fresh reserve setup all 48 throw paths matched, including the four physical slot and direction combinations.
* Robo-Fortune child 2 and Black Dahlia child 20 may supply the first active strike. The original collision routine runs on the eligible child. A simultaneous eligible reserve or an unrecognized interactive child stops this path. Valentine emits defender child 19 during a throw escape, so its native clock is kept on the opposing side.

## Reserve release order

The original scene loop at 0058C040 saves the linked victim before the owner scan. After a negative selector clears the link, that victim still receives a visit through 0058C1A8. The [release regression](../tests/roster_reserve_release_test.py) starts at the reserve's queue index with the two points already present. It uses measured pre- and post-owner states, then runs the original victim callback through 00499A9E. Peacock's stop falls from nine to eight at tick 101, Painwheel's at tick 55 or 57 and Umbrella's from three to two at tick 72. This is a timer observation independent of the visible pose.

Squigly and Eliza release with zero stop. The following tick is a separate traversal. Both active points precede the reserve at 0058C103. The victim first moves and then receives the new freeze through the last-contact operand 81:34. Squigly move 145 records 18–19 release and then assign twelve ticks. Eliza move 155 records 40–41 assign ten after release. The [order supplement](../scripts/roster_reserve_order.py) repeats both directions of each grounded throw, both player positions and both opponents. Its 96 cases overlap the primary inputs. The [queue test](../tests/roster_reserve_order_test.py) reads the original visit sequence and checks the old and new observations up through unlink, or through departure for the 32 successful tech controls. Report the supplement separately or replace those original cases once. Adding the passes to the primary total would double-count them.

The W46 measurements preserved every tech frame and every ordinary or late-tech frame through unlink. The original visit test also reproduced the first traversal after unlink in eight independent trials. In the right-facing mirror, Squigly releases at tick 36 or 44. Her back throw leaves the target at X 1370, Y 0. On tick 37 the target reaches X 1338, Y 19, before the reserve freezes it. The immediate successor after the assignment is 146. Eliza's releases occur at tick 165 or 162, with successor 156. Her back throw sends the target from X 1420, Y 0 to X 1393, Y 23 before the pause.

## Point camera and throw inputs

The [camera supplement](../scripts/roster_reserve_camera.py) preserves these two post-release paths and replays all 816 grounded throw inputs under one camera setup. The lead and the opposing point supply the two native camera tracking positions throughout. The lead receives a fixed physical direction on ticks 60–77 derived from the requested starting facing. In the older setup the direction followed the reserve's later facing. A back throw could therefore turn the lead's own retreat into a walk forward. That altered subsequent body separation even when the throw records themselves agreed.

The independent camera checks use the original 0057F150–00580448 update for the horizontal motion limits. This is a controlled two-point camera experiment. Whether every reserve capture also redirects the victim's focus through a separate physical holder needs further scene evidence. In a separate diagnostic modeled on the Egret attachment, the Umbrella back throw changed the tick 11 center from 1215 to 1204. That diagnostic is excluded from the two-point comparison.

The [camera regression](../tests/roster_reserve_camera_test.py) checks the sampled input and both tracked actors across both physical slots and facings. With `--previous` pointing to the W45 primary reserve reports and `--reports` pointing to a complete camera report directory, it also checks every earlier confirmation against the later host. The camera cases replace the corresponding grounded throw inputs. They include the 96 order probes and share their eligibility rules. The Black Dahlia move 140 record 16 post-release write requires its own queue check. No agreement on an unrelated trace establishes that behavior.

## Combining the reserve reports

The [reserve audit](../scripts/roster_reserve_combined.py) checks two host runs from the same build. The first uses the frozen primary observations, whose inventory digest covers each case list and each original trace file. The second uses the complete camera set. The manifest records the original key, input hash, result hash and raw original digest for each case, including the earlier comparison for every replacement. A lost match or a changed original observation on an already matched case fails the audit. Independent runs with a new set of original traces need their own inventory check.

```powershell
$run = 'build/roster-first47'
python -B scripts/roster_reserve_combined.py --build build/roster-w47 --reserve "$run/reserve" --camera "$run/reserve-camera" --out "$run/reserve-manifest.json"
python -B tests/roster_reserve_camera_test.py --dump build/roster-w47/skullgirls-foit-dump.exe --previous build/roster-first45/reserve --reports "$run/reserve-camera" -v
```

W47's two-source audit retained 536 previous throw matches and confirmed 224 more. The other 56 throw inputs still differed. The resulting 6,004 observations included 5,708 matches, 116 unreached actions, 160 differences and 20 unsupported results over 222,756 checked ticks. The 16 Black Dahlia tick-20 tech attempts miss the intended escape in both original banks. Where an earlier field differs, the report retains that difference and the separate intent marker.

The [live child extension](../scripts/roster_reserve_children.py) uses the original creation-order child pass after the reserve's scan. It counts only requests made directly by the root. Squigly's child 53 emits child 54. The owner's Remote Stab exits its loop at tick 50 and departs after 71 visible ticks. Harpoon uses child 51 and enters its whiff at tick 49, with 109 visible ticks. The named dummy supplies transformed hurt boxes and has no active contact callback. A possible contact therefore ends this particular measurement.

```powershell
python -B scripts/roster_reserve_children.py --build build/roster-w47 --out "$run/reserve-children"
python -B scripts/roster_reserve_children.py --build build/roster-w47 --out "$run/reserve-children-far" --character marie --filter 'action-24[.]' --gap 2000
python -B scripts/roster_reserve_combined.py --build build/roster-w47 --reserve "$run/reserve" --camera "$run/reserve-camera" --children "$run/reserve-children" --out "$run/with-children.json"
```

The optional child report must cover exactly the 32 previously looping inputs. The audit verifies every field before the new child-dependent branch. An earlier stop remains separate, preserving the longer primary comparison. A different starting gap creates a separate input ID and never replaces the original case.

On W47 all eight Squigly and twenty Marie actions completed and matched. Gigan Beam returns after 82, 90 or 98 ticks. Light and medium Gigan Punch take 64 and 92 ticks. The heavy action reaches the dummy's hurt region on tick 115, so those four original-gap comparisons stop there. With a separate 2,000-unit gap the four heavy actions matched all 134 ticks. The action timing at that gap does not establish an outcome at the earlier overlap.

### Marie's heavy punch against a live point

The [contact probe](../scripts/roster_reserve_punch.py) retains the four 1,300-unit inputs for `Marie_GiganPunch_Assist_H` and their original setup. Both points advance with neutral input. The camera follows their physical slots and the reserve enters the ordinary child queue. This gives the defender a live record for the collision callback. Starting with a stationary first idle pose instead produces the same overlap and timing in a separate control. The earlier isolated stop and 2,000-unit controls retain their own reports.

```powershell
python -B scripts/roster_reserve_punch.py --build $build --out "$run/reserve-punch"
python -B tests/roster_reserve_punch_test.py --dump "$build/skullgirls-foit-dump.exe"
```

All thirteen named fields agree with the isolated reference through tick 114. At tick 115 child 35 in `Gigan_Punch_End` displays pose 1529. The target displays pose 6. The original `0049e470` registers one unblocked hit for 1,000 damage, leaving 14,500 HP. The punch pauses for 11 ticks and the target for 16. The child clears its owner's slot AD on tick 128. The owner follows the link from 179 to 180 on tick 129 and begins `NotPoint_ExitScreen_Taunt` on tick 145.

The hit sets the victim's pointer at +37C to the reserve. At tick 134, `0049bf24` accumulates a four-unit impulse for that owner. The camera limits clip the right-facing reserve from 1,500 to 1,498 and the left-facing reserve from 2,250 to 2,251. The next positions are 1,499 and 2,250. The projectile's height also depends on the stage floor. On tick 11, adding the velocity in world coordinates and subtracting the floor gives 14.400001525878906. Adding it directly to the relative height gives 14.399999618530273.

The isolated collision-enabled host trial matched all 25 fields through tick 144 in both slots and directions, including reverse-order replay with state restoration. The original continues until all children retire. The attack and voice instances enter their final destruction records and disappear on ticks 248 and 304 respectively. A separate host diagnostic confirmed those removal ticks. The scored rows end at reserve departure and do not certify the complete exit animation or every later child coordinate. Replaying all 28 isolated Marie child and distance controls preserved their 2,776 host observations, including the four earlier overlap stops.

## Delayed contact writes, anchors and direction

The [follow-up runner](../scripts/roster_reserve_followup.py) supplies 48 grounded Black Dahlia throw controls and 16 named Eliza actions. These replace only the corresponding camera and primary inputs. The [direction runner](../scripts/roster_reserve_direction.py) covers the 48 grounded Eliza throws independently. Add either report directory to the reserve audit using the matching flag.

```powershell
python -B scripts/roster_reserve_followup.py --build build/roster-w47 --out "$run/reserve-followup"
python -B scripts/roster_reserve_direction.py --build build/roster-w47 --out "$run/reserve-direction"
python -B tests/roster_reserve_direction_test.py --dump build/roster-w47/skullgirls-foit-dump.exe -v
python -B scripts/roster_reserve_combined.py --build build/roster-w47 --reserve "$run/reserve" --camera "$run/reserve-camera" --children "$run/reserve-children" --followup "$run/reserve-followup" --direction "$run/reserve-direction" --out "$run/with-direction.json"
```

* Black Dahlia 140 releases at record 15 on tick 53. Record 16 writes twelve to the victim's 81:34 after its next free step, leaving the owner at zero. All 48 W47 field sequences agree, including the 16 that still miss the intended escape. The latter stay classified as unreached.
* Eliza's taunt immediately enters 189. Its shared effect initializer clears only the child's own 39, and child 41 remains a local emission. All four 85-tick taunts agreed. Her three Sekhmet commands enter a 259 marker that scans the 295 return link. Child 42 writes parent flags 15 and 13 during return. The first determines facing on record 295:2 and the second gates the 296 → 214 handoff. The last position read is the parent's pre-motion 9:A0. On the right-facing light command, the actor moves from 1522 to 1500 at tick 76 and enters 214 at tick 77. The native actions last 97, 110 and 105 ticks across both slots and directions. The W47 host departed early on these twelve paths.
* The [independent direction test](../tests/roster_reserve_direction_test.py) enters the original stage at 0058C040 with the two active points and the newly summoned reserve. On tick 19 the victim visit at 0058C1A8 executes 004983DA–00498423. In the right-facing Eliza mirror back throw, victim X 1491 and attacker X 1500 produce a positive slot 18. A successful escape on tick 21 reads 41:18 into 41:38. This gives X 1823 and facing right. The front throw leaves slot 18 negative. With this correction all 48 W47 throws agree, preserving the 40 earlier matches exactly.

The Marie medium-punch emission count also depends on immediate records. Move 114 record 7 and move 124 record 11 each have seven authored visits while 3A stays set. Each child 12 updates the spawner's A8 and A9 before the next marker applies the modulo. In the seeded right-facing crouching probe the launch angles are 50, 43, 36, 29, 22, 15 and 8 degrees. The reserve comparison observes the immediate count and first X only. The separately inspected host fragment selector started at A8 zero while the original fixture started at three. This comparison cannot certify matching cosmetic random draws.

## Reserve supers

Filia performs Gregor against Filia before the handoff. The selected reserve belongs to the fighter under test. The original source replay measures Gregor through flash exit and the input immediately preceding selection. For the seven-input command the recorded origins are 1470.5 facing right and 2278.5 facing left. The reserve uses the two-hop point pointer, the measured team state and its own offscreen input links. Circular commands use the original signed rotation accumulator at 004A3810. The actual original command and tick must match the requested branch.

Like the [Filia handoff fixture](filia-comparison.md), the two horizontal camera edges on the fifth hidden frame are environmental inputs to the original launch. They are recorded in the case, checked for a valid interval and included in its cache key. This check establishes motion under those edges. It cannot certify correct camera tracking through the handoff. The x86 replay returns 21 launch observations, follows the command's authored selection through `DHC_EndBranch` and checks the first visible super and its meter debit. For Valentine, AED record 0 raises the available 400 to 402.5. A later record spends 400, leaving 2.5. The first meter change alone would miss the charge.

The prepared mode supplements neutral controls for commands requiring live reserve flags. A neutral rejection checks only the selector and counts as one decision sample. The prepared positive must independently select the intended super. The source assignments are Valentine’s Syringe Load A, B and C record 24 for flags 23, 24 and 25, Squigly’s Taunt record 12 for flag 30 combined with the Dragon or Whip stance tick assignment for flag 15 or 16, and Eliza’s Taunt record 19 for flag 23. The separate tag regression exercises these latches across outgoing startup and the offscreen idle dispatcher. Neither isolated segment proves persistence through every possible team transition. Valentine also has a distinct `DHC_Out_ClearLoadedPoisons` branch. Painwheel's flag 17 still needs a verified positive producer. Its neutral check cannot establish activation of that branch.

The W44, W45 and W46 prepared runs each matched all 312 cases, consisting of 296 launch sequences and 16 explicit neutral rejections. The reverse host run restores state during the entry. Prepared state records an explicit precondition and does not establish how every order of tags can produce it.
