# Point attacks and landing timing

The [combat audit](roster-combat-results.md) compares the same input streams on W31 and W37. Only the [point throw measurements](roster-point-release.md) use a revised original. The checks described here use the unchanged original timelines. Ticks start at zero. A mirror and a match against Filia cover both player assignments and both physical directions.

## Parasoul

The original survey had 44 Parasoul frame differences and 54 other unmet outcomes. A full replay must still check the requested action after each frame difference clears. Six air guards never blocked in the original. Four used j.B+LK and two used j.D+MK.

| Sequence | First observation | Engine behavior |
| --- | --- | --- |
| Descending j.B+LK hit | Tick 38 in the mirror, 39 against Filia | The attacker has already crossed the victim. A right-facing attack sends the victim right at 10 units per tick, facing left. A left-facing attack reverses both. Two further hits occur eight ticks apart. The incoming reaction can still turn the victim. |
| j.D+MK bounce | Tick 30 on descent, 36 on a close mirror hit, 41 on a descending block against Filia | The point moves up 20 units on entering move 142. Its own pause begins at ten while the victim has nine remaining. The freeze holds the new height. |
| Airborne j.MP guard | Tick 56 in the mirror | The defender reaches the floor on tick 55. The last guard update follows immediate landing links to WalkBack, record 1. Movement starts that tick, with 2.625 units of velocity remaining after friction. The Filia control stays in move 372. |
| Jumping guard checks | Before either point commits its floor step | The other fighter reads the support flag published at command scan. Landing later in the frame must not change an earlier guard decision. |

The [supplemental set](parasoul-outcomes.md) changes spacing, command timing or starting meter to exercise actions missed by the original inputs. Its results stay separate.

## Shared behavior

### Landing

A falling attack can retain its pose, downward speed and live attack on the tick that reaches the floor. The following command scan evaluates the authored landing conditions. Annie’s Re-Entry retains negative velocity through the landing records. Destruction Pillar, Squigly’s dive kicks and Valentine’s air specials have their own landing links.

Beowulf’s j.MK sets slot A8 before its loop. The landing scan now respects a qualified j.MK_Land link ahead of the generic JumpLand_NoBlocking fallback. The close hit keeps 153 on tick 57, enters 154 on 58 and reaches 155 on 60. The whiff enters 154 on tick 49.

### Guard exit

The opponent reads the threatening record even when an immediate link has already put the attacker into Stand. In the original, record bit `0x100000` contributes to the primary actor’s flag at `+366` and the opponent sees that flag in slot 8. For Big Band s.LP, Stand is visible on tick 35. The mirror defender enters 410 at 36 and 411 at 37. Filia enters 362 then 363. The replay preserves the signal over a frozen update. The [extra air guards](parasoul-outcomes.md) also exercise immediate links on takeoff and the frame when the defender changes facing.

### Height

Attack records that read or write A1 use stage coordinates. On the training stage the floor is 64 units above the origin. Both the point and each new queued spawn must return to floor-relative coordinates. An intermediate build omitted the conversion in the queued requests, causing 142 previously matched inputs to differ. W32 is retained under `build/roster-full32` for diagnosis only.

### Pauses

Eliza’s s.MK and Fukua’s j.HK write the attacker’s own pause from an immediate record. The command scanner can buffer another move during this pause. The animation clock does not advance.

### Held records

Eliza’s c.HK adds speed on each tick of record 10, from 4 to 8 to 12 on ticks 22–24. Fukua’s c.HK writes speed before friction and retains 0.5 on ticks 14–15. Evaluating held records also advances Drill Rush counters. The damage goes from 300 to 500 on tick 35 for medium, tick 125 on delayed medium, and from 300 to 600 on tick 45 for heavy.

### Guard distance and repeated hits

Filia's guard entry tests a distance below 275. She leaves an existing guard above 275. At exactly 275 she can retain the current guard. The Ms. Fortune s.HP controls measure both 274 and 275 at ticks 49–51 in the four physical assignments against Filia.

A conditional hit reselected on a held record can connect again. Fukua's delayed heavy Drill Rush holds record 10. The first hit lands at tick 116, then the attack stays spent on 117–119. It becomes eligible again on 120, 126, 132 and 138. The final hit uses 600 base damage. An ordinary held base descriptor retains its spent state.

### Attack descriptors

A new move can inherit a spent attack. A cleared attack can also be replaced by a live one before the next hit count is sampled. See [the independent eligibility checks](roster-umbrella-contacts.md).

### Throws

A script assignment for the last opponent must only be delivered once. When a strike connects after release the surviving throw clock also needs the new contact and stop state. See [the release audit](roster-point-release.md).

Beowulf’s normal throw success records enter the shared attachment controller. The original ground sequence attaches on tick 11, shows the escape on 14 and enters the paired tech on 17. Air throws attach on 19 and show the escape on 22. The unbroken grabs require separate evidence for GrabMode positions and exact airborne rounding.

### Held attacks and airborne defense

Big Band's Brass Knuckles and Take the A Train update slot AA on held ticks. A three-tick record can decrement the counter three times before the next link. The medium trials reach 183 at tick 58 and 194 at 55. On the delayed Brass input, standing MP enters 115 on tick 28 after the immediate flag change. Grounded sliding impacts enter their authored reaction before stop. For trips, slides and floor bounces, the stage clips horizontal travel against the camera before testing the remaining path against the floor.

Robo-Fortune's normal dispatcher publishes the rising flag before j.HK. The point runs each move script and its tick overrides on immediate records as well as visible ones. The primary checks include j.HK damage 100 on tick 12, standing MP record 19 on tick 26 and light Spinny damage 400 on tick 23.

An airborne block can read its previous local recoil when the next strike connects. Landing pre-block keeps the incoming horizontal step on the first tick and can also begin on the next landing record. Annie's command scan reads the opposing point's last published support flag. See [Peacock's air impact probes](peacock-outcomes.md) for the separate projectile response.

## Reproduction

Run [the combat comparison](roster-comparison.md#working-from-w31) and then [the timing test](../tests/roster_contact_timing_test.py). It verifies named cases, orientation coverage, complete grades, the independently recorded impact or landing ticks and the simulator identity. The comparison checks both continuous and restored execution. Use [the open-case index](roster-open.md) for differences outside those sequences.
