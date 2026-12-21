# Parasoul follow-up controls

The [generator](../scripts/parasoul_followups.py) uses the paired native runner and compares both point actors through the last supplied input. The [offline check](../tests/parasoul_followups_test.py) pins the input and original frame digests, actual transitions, contacts, life, release and restoration. The 192 trials are separate from the 1,360 combat inputs and earlier supplemental trials. They exercise 22 eight-way families plus a 16-input timing sweep. Each family covers both player assignments and both physical directions against Parasoul and Filia. The extra timing scan holds the setup fixed at P1 right against Filia. All ticks below are zero-based.

| Group | Inputs | Ticks | Native observation |
|---|---:|---:|---|
| Bounce | 64 | 9,993 | Six buttons after j.D+MK make different immediate transitions through 143–148 and display the corresponding air normals. A single LP edge also tests the input window. |
| Super cancels | 24 | 8,640 | s.HP hits at 23. Silent Scope, Motor Brigade or Crimson Hunting starts at 35. The three controls check life and hit counts through recovery. |
| Air | 72 | 15,664 | Air Tear Toss starts at 14. Each of eight follow-up buttons on 29 produces the intended normal without requiring contact by the tear. The launcher controls hit at 20 and display super jump at 31. |
| Defense | 16 | 2,448 | Air pre-block begins at 12. Against a jumping LP, the defender pushblocks on 28 in the mirror and 26 against Filia. The other control blocks jumping HP without pushblock. |
| Kara | 16 | 2,016 | An air or grounded jab leads to a throw on the next tick. The controls check capture, damage, release and attacker recovery. The victim is still in recovery when these two input streams end. |
| Total | 192 | 38,761 | The outcomes and first differences are stored independently from earlier reports. |

## Findings

After four neutral ticks and four up ticks, down+MK on 22 contacts at 29. Move 142, `j.D+MK_Bounce`, starts at 30. It clears the previous hit descriptor and writes a fresh ten ticks of stop to local 34. The only other direct writes to 34 in Parasoul's installed point records are in Wallsplat_Impact 327 and Hit_Freeze_End 354. Both are reactions. In the W49 host, `freeze_fighter` only scanned attack inputs when the *current* move had already made contact. The transition had reset that counter. Allowing the existing command latch to scan during the authored bounce restored the six follow-ups. No timing or damage value was added to gameplay.

An LP edge on 29 or 30 goes directly to j.LP without visiting 142. Edges on 31–40 are retained and take effect when stop expires on 41. Inputs on 41, 42 and 46–48 take effect on their own tick. The original comparator retains the two early inputs as notes. It also retains eight repeated down+MK cases as notes because its source check uses the first occurrence of 141. The supplemental check independently requires the second 141 after 142 and a second real contact at 64. No prior grade is changed.

The paired combo-recovery fixture previously ran only for Painwheel. When s.HP cancels to Motor Brigade, the victim reaches Stand on 94 before the first bike hits at 96. Without the authored reset, the old reference incorrectly counts the earlier punch in the bikes' damage scaling. The standalone runner loads a private copy of [the original reset adapter](../scripts/roster_combo_recovery.py) and adds Parasoul Stand. It executes the original `0049AB40..0049AB5D` branch only with the serialized reset flag and a live combo counter. Both source files participate in the cache key. With the branch present, Filia's life after the third bike at 108 is 13,660. All six bikes leave 12,784 life in either matchup. The same comparisons cover two control supers. Older adapters, inputs and banks are unchanged.

## Measured builds

| Host | Full gameplay matches | Confirmed | Equal notes | Differences | Frames measured | Rollback differences |
|---|---:|---:|---:|---:|---:|---:|
| W49 `28a08259` | 127 | 125 | 2 | 65 | 38,761 | 0 |
| W50 `c60ba537` | 184 | 174 | 10 | 8 | 38,761 | 0 |
| W51 `bd56407e` | 192 | 182 | 10 | 0 | 38,761 | 0 |
| W52 `3873f44c` | 192 | 182 | 10 | 0 | 38,761 | 0 |

All 57 W49 bounce differences first appear at 41. They are resolved on W50. The eight remaining W50 differences occur at tick 8 during takeoff, when LP immediately starts j.LP in the original. The host displays one tick of JumpRise instead. Both then begin air throw 174 on tick 9. W51 selects the jab on the original tick in all eight cases.

## Reproduction

Run from the repository root using the build under test. Choose a fresh output path for each new host. The existing cache can be reused.

~~~powershell
$p = "build/agent-coverage/p16/ps"
python -B scripts/parasoul_followups.py --emit "$p/final.jsonl"
python -B scripts/parasoul_followups.py --build build/roster-w51 --cases "$p/final.jsonl" --cache "$p/reference" --out "$p/final-w51" --fast --jobs 1 --batch 48
python -B tests/parasoul_followups_test.py --reports "$p/final-w51" --cache "$p/reference" --build build/roster-w51
~~~

For the frozen W49 comparison, use `--baseline-w49` with its own build and reports to require the exact set of 65 historical differences. The normal gate rejects any differing frame or changed original. The comparison may return nonzero for equal action misses. Run the offline check to distinguish these notes from actual differences.

## Limits

The exploratory close Snap Out case in `build/agent-coverage/p16/ps/bb1-w50` stops at tick 109 on a conditional or capture descriptor. The [selector audit](parasoul-transition-audit.md) extends the close strike through recovery in separate W52 cases. It also shows that the earlier `first-kara-back` input reaches the forward throw dispatcher. The back throw requires Back with the initial jab. All earlier cases and grades remain unchanged. Reserve replacement after a snap, every incoming predicate and other opponents remain outside these comparisons.

## Takeoff and contact controls

[The contact generator](../scripts/parasoul_contacts.py) supplies 384 separate inputs to the stock paired runner. Every family covers both opponents, slots and directions. The [offline audit](../tests/parasoul_contacts_test.py) checks the inputs, installed geometry, raw original trace digests and per-case outcomes. These cases are separate from the 192 above.

| Group | Inputs | Ticks | Original behavior |
|---|---:|---:|---|
| Takeoff | 144 | 18,288 | Neutral, forward and backward jump starts, LP on ticks 7, 8 or 9 and HK on 8, plus the other six air attacks on neutral takeoff. |
| Jab boundary | 24 | 2,520 | A jab from each of three starting distances against an idle defender. |
| Counter hit | 32 | 3,200 | Jab against neutral and three HP startup offsets. Life falls from 15,500 to 15,200 against neutral and to 15,050 on counter hit. |
| OTG | 32 | 6,720 | A corner sweep alone or followed by c.MK or c.LK. Follow-ups enter the grounded hit reaction and deal additional damage. |
| Recovery | 48 | 8,880 | Incoming sweep from neutral and directional LP on tick 54, 73 or 84. Recovery is earned through real hits. |
| Guard | 32 | 3,680 | Standing pushblock attempted at ticks 11, 19, 23 and 26. |
| Release | 72 | 19,080 | The shortest accepted charge and one shorter release, a held control, and all three air toss strengths on release and hold. |
| Total | 384 | 62,368 | Both players' public fields throughout each input and restored host execution. |

### Timing and geometry

The first eligible airborne attack is selected on tick 8, including an LP pressed one tick earlier. The launch marker publishes airborne stance in 3E and requests a rescan in 3A. W50 restricted that scan to movement and air guard. A second issue appeared after forward or backward air attacks. The immediate `j.Anim_EndBranch` move 108 reads the sign of local horizontal velocity and selects 98 or 100. Falling straight down uses the 96 successor.

The audit reads attack boxes for sprite 221 and hurt boxes for sprite 4 from the supplied FOIT dump. For every vertically overlapping pair it calculates the sum of the facing edges. The maximum is 426 + 106 = 532 against Parasoul and 426 + 102 = 528 against Filia. P1 and P2 have staggered idle clocks. The miss control preserves the unmodified defender sprite on the actual scan tick. Both touching and one unit inside hit on tick 11. One unit outside misses. In the counter trials, ordinary damage increases by 150 against HP startup. For Filia, W50 showed the correct pose, damage and recovery position but the canceled normal's cursor on tick 35. The Stand handoff must clear that stale cursor without replacing a normal actually selected by recovery.

The corner sweep hits at tick 22, removing 1,050 life. Inputting c.MK at 67 or 72 produces OTG damage on 80 or 85 and leaves 13,875 life. The c.LK control on 72 hits on 80 and leaves 14,250. The independent sweep recovery set uses no corner and requires the opposite fighter to hit Parasoul. Against Filia the directional rolls start on 74. In mirrors they begin on 57 for the earlier edge and 80 for the later one. At 84 the input misses the window in both matchups, followed by wakeup 447. These 16 cases retain their notes. The four mirror pushblock attempts on tick 11 are interrupted on the same tick, while the Filia controls block and then push. Later attempts reach 413 in both matchups.

Holding LP through 35 back samples then releasing on forward fails to start Napalm Shot. The 36-sample release starts it on 100. Holding LP instead of releasing does not fire. Holding a kick before jumping and releasing on back after down and down-back enters air Tear Toss at 74. Keeping that same kick held prevents it. All eight shorter-charge attempts remain notes. The release controls measure the input and fixed follow-up duration, including any resulting contacts. A delayed projectile may still have the victim in recovery at the final tick.

~~~powershell
$p = "build/agent-coverage/p16/ps"
python -B scripts/parasoul_contacts.py --out "$p/contacts.jsonl"
python -B scripts/roster_native.py --build build/roster-w51 --cases "$p/contacts.jsonl" --cache "$p/reference" --out "$p/contacts-w51" --jobs 1 --fast --batch 48
python -B tests/parasoul_contacts_test.py --reports "$p/contacts-w51" --cache "$p/reference" --build build/roster-w51
~~~


### Measured builds

| Host | Full gameplay matches | Confirmed | Equal notes | Differences | Frames measured | Rollback differences |
|---|---:|---:|---:|---:|---:|---:|
| W50 `c60ba537` | 236 | 208 | 28 | 148 | 62,368 | 0 |
| W51 `bd56407e` | 384 | 356 | 28 | 0 | 62,368 | 0 |
| W52 `3873f44c` | 384 | 356 | 28 | 0 | 62,368 | 0 |

The W50 baseline has 136 takeoff differences and 12 counter-hit differences. Run the contact audit with `--baseline-w50` against that host to require the original set. W51 agrees across all 576 combined trials and 101,129 ticks in the two matrices, with 538 original outcomes confirmed and 38 equal notes. The standalone reports are in `build/agent-coverage/p16/ps/final-w51` and `build/agent-coverage/p16/ps/contacts-w51`.

A separate diagnostic in `build/agent-coverage/p16/ps/resumption-w51` checks 16 Filia jab inputs after HP interruption. Input on 31 leaves Filia standing on 35. Input on 34 or 35 starts jab 97 on 35. Input on 36 leaves one tick of Stand before the jab. W50 differed in eight cases. All 16 agree for the full 2,000 ticks on W51, including rollback. These are outside both matrices.
