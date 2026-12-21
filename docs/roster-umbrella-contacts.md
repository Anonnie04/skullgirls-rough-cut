# Umbrella contacts and hit eligibility

These measurements compare the isolated PC4 host to the original x86 rows used by W31. The host was built from the shared point, landing and guard changes plus the character pilots. Its SHA-256 is `5e59ba7a195ada18a46d7ad69291338d7cc06a1a0c586685dbec5e650c029e7c`. The local inputs and original bank identifiers are in `build/roster-full31/<character>/inputs.jsonl` and `report.json`. The PC4 results are in `build/agent-character/p10/pc4-catch.json` and `pc4-test.json`. Ticks and records are zero-based. The positions and signed velocities below use P1 facing right.

## Integrated W37 replay

In W37 all 24 stagger and grounded bounce scenarios below passed through recovery in both player assignments and directions. Reaction codes 11 and 7 follow the authored impact records before hitstop. The stagger loop publishes the clamped horizontal recoil and the grounded floor bounce publishes the upward speed. The four mirror j.HP block cases now agree on entry to the grounded guard loop at tick 64. The j.MK → j.HK cancels now retain the airborne reaction on the floor-contact tick. See the [W37 comparisons](roster-record-timing.md) for the four s.HK inputs that agree through tick 35 but remain incomplete.

The descriptor test still matches all 1,280 selected ticks. Of the 64 full inputs, 52 met both survey and gameplay checks, 0 differed later and 12 matched without reaching the requested action. Rollback produced zero differences.

## Scope of the pilot

The focused Umbrella replay checked 33,952 original ticks across 280 inputs against Umbrella or Filia, with both player assignments and facings. All 100 previously matching inputs still matched. Of the 170 W31 differences, 124 matched, 36 still differed, and 10 reached an unsupported s.HK capture. Ten other inputs were already unsupported. The restored runs had zero differences. These are local pilot results. Use the [roster ledger](../CHARACTER_PARITY.md) for the integrated build.

## Descriptor lifetime and the observer

A move transition clears the move's counters. An installed attack can survive that transition. If it already connected, starting the next move must preserve its consumed state until a record clears or replaces the descriptor. Conversely, a prior resolved flag without a live descriptor does not prove that a new attack has already connected. The trace takes its pre-update snapshot only when a descriptor exists.

The [descriptor regression](../tests/roster_descriptor_test.py) checks named inputs independently of prior pass or failure labels. It validates the saved original contact counts, HP and both stop timers. It compares every recorded field from one tick before the first contact through the disputed link and the end of the freeze. The normal comparator also grades every full input.

| Character and action | Original contact ticks | Disputed tick | Evidence |
| --- | --- | --- | --- |
| Annie j.HK block | 30 | 47 | Move 150 links to itself with the spent descriptor. The block count stays at one. |
| Cerebella j.D+MP | 23 | 42 | Move 121 enters 122 without another hit or block. The hit victim has two frozen ticks left. |
| Ms. Fortune BBX | 89, 95, 101 | 101 | A fresh attack is eligible after the previous descriptor clears. The third hit leaves 14,450 HP. |
| Umbrella j.HP | 34, 42, 50 | 50 | Move 172 record 3 has a fresh descriptor. The third hit leaves 15,050 HP, or the third block leaves 15,500. Both stop timers read 3, 2, 1, 0. |

Run from the project root with the build containing `filia-trace.exe`.

```powershell
python -B tests/roster_descriptor_test.py --build build/roster-w37 --reports build/roster-full31
```

The default exit status covers the descriptor windows and restored playback. Add `--require-full` to require every complete input to match. PC4 matched all 1,280 window ticks across 64 inputs, with zero rollback differences. Across the 11,488 full-input ticks, 24 streams matched, 32 differed later and 8 missed their requested outcome. A correct window alone cannot qualify a full input.

## Slurp 'n Slide

Move 219 subtracts 1.25 from horizontal speed with a scripted lower bound. The move script runs before each record, including immediate records. In `umbrella.vs-umbrella.p1.s-slurpnslide.special.r`, speed 27.5 on tick 59 becomes 25 on tick 60 after two applications. Applying it once yielded 26.25.

The next mismatch was in move 221. Tick 82 ended at X 2062.650146484375, Y 0. The recovery records on tick 83 request a combined displacement of +10, −111 with a floor offset of 110. The original clips both axes to the intersection with the floor. X becomes 2072.56005859375 and Y becomes −110. Applying the record positions before the floor step spent all ten horizontal units and produced X 2072.65015. The pilot passes those record deltas into the shared floor step as pending displacement. All 16 immediate and delayed-release inputs matched.

## Earlier PC4 impact differences

**Move 139 following s.F+HP.** The two early descriptors in move 137 have responses `[1, 2, 0, 0]`. They advertise an attack but lack grounded responses. Skipping grounded contact there resolved the block and early-contact differences. All eight close hits now agree through tick 45. On tick 46 the record 11 strike is visible at record 12. Both sides agree on 14,400 victim HP and 12 ticks of stop. The incoming script sets local X speed −5 and reaction code 11. In Umbrella's `Hit_Stagger` entry 382 the negative-speed variant clamps it to at most −8. The original enters `Hit_Stagger_Loop` 383 with world speed +8. PC4 shows move 21 and +5. Against Filia both show 317 but PC4 still reports +5. Check stagger admission in `enter_point_impact` and whether the first authored record's local speed reaches the host recoil state during stop.

**Move 174 j.HP_Land.** In all eight close inputs, the next difference after the earlier j.HP hits occurs on tick 67 at attacker record 6. Both sides report five hits, 14,154 victim HP, 12 ticks of stop and world X speed +4. Record 3's incoming script writes reaction code 7 and Y speed −20. The grounded `Hit_Floorbounce` path in the Umbrella table links through 369 and 371 to `Floorbounce_Land_ForReal` 372. Its first record negates Y speed. The original shows +20 while PC4 retains −20. The mirror reports victim move 372 versus 276. Against Filia both show 306 with different Y speeds. The eight j.MP to j.HP cancels show the same sign error at tick 66 in mirrors and 69 against Filia. Check the grounded entry for code 7 separately from the airborne bounce and throw-release paths, then check velocity publication after the immediate records.

The four mirror j.HP blocks diverge earlier on tick 64, when the original victim enters `s.BlockIdle` 427 and PC4 enters `s.BlockIdle_AfterBlockstun` 428. They do not establish a bounce result. The impact checks above identify candidates for a later replay. The pilot did not implement the remaining stagger or bounce corrections.
