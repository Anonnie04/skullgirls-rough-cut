# Robo-Fortune Superlaser controls

The four unsupported left-facing rejection checks do not show a rejected super. **All four original replays accepted the super from 99 starting meter and dealt 30 hits.** The corresponding 100-meter controls also accepted it. The fixed target names only the right-facing startup, so the left-facing controls cannot certify a rejection.

This investigation leaves the published inputs, target IDs, reference banks and grades unchanged. It covers the 24 Superlaser inputs in `build/roster-full29/robofortune` and `build/roster-full30/robofortune`. Their input and result rows were identical across builds. The W30 host digest begins `78ed3a68`. All 24 used original bank `df643c53fd8c851f84a99f44e1a694b8ca7ffdc4ae2f0763702b02819bdd538d`.

## The four unresolved checks

| Tested fighter | Opponent | Immutable input |
| --- | --- | --- |
| P1 | Robo-Fortune | `robofortune.vs-robofortune.p1.s-superlaser-below.meter.l` |
| P2 | Robo-Fortune | `robofortune.vs-robofortune.p2.s-superlaser-below.meter.r` |
| P1 | Filia | `robofortune.vs-filia.p1.s-superlaser-below.meter.l` |
| P2 | Filia | `robofortune.vs-filia.p2.s-superlaser-below.meter.r` |

The final letter gives P1’s facing. A tested P2 faces the other way. Each row points to the corresponding `s-superlaser-min.meter` input with identical buttons, starting positions, opponent, port and facing. Only the tested fighter’s meter changes from 99 to 100.

## What the frozen traces show

For each of the eight port, opponent and direction combinations, all 317 original snapshots were identical at starting meter 99, 100 and 500. This covers 7,608 observations across 24 inputs. These snapshots omit meter and intermediate records. All 24 host reports have no differing fields and no rollback discrepancies. In both directions the first hit is on tick 143 and the thirtieth is on tick 259, with a hit every four ticks. The opponent finishes at 12,318 life. Ticks here are zero-based.

| Tested facing | Slot `0x38` | Startup at 6 | Charge at 107 | Loop at 143 | Recovery at 263 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Right | +1 | 181 | 183 | 185 | 187 |
| Left | −1 | 182 | 184 | 186 | 188 |

The installed Robo-Fortune move table gives `s.SuperLaser` (180) a default successor of 181 and a conditional transition to 182 when slot `0x38` equals −1. The destination names explicitly identify `s.SuperLaser_Start_FacingRIGHT` and `s.SuperLaser_Start_FacingLEFT`. The dispatcher runs on the same tick as startup.

## Meter during command selection

A separate in-memory x86 replay observed slot `0x42` before and after each record on the command tick. It used the same input masks and gap of 780. All 24 original 16-tick prefixes matched their cached observations exactly. Further 16-tick probes changed only starting meter, using 0, 95, 96, 97 and 98 for each of the eight configurations.

| Starting meter | Tick 6 record order | Meter after selection |
| ---: | --- | ---: |
| 97 | 162 | 99.5 |
| 98 | 162 → 180 → 181 or 182 | 100.5 |
| 99 | 162 → 180 → 181 or 182 | 101.5 |
| 100 | 180 → 181 or 182 | 100 |
| 500 | 180 → 181 or 182 | 500 |

The first record of `s.Laser_L` (162) grants 2.5 meter. At 98 and 99 this reaches the 100-meter check before the same tick’s command rescan. At 0, 95, 96 and 97 the light laser stays selected through the measured prefix.

Full 317-tick replays at 97 and 98 confirmed the distinction in all eight configurations. At 97, the light laser deals one hit and leaves 14,850 life. Its meter reaches 104 on tick 24, after the command window. At 98, the super spends 100 meter on tick 39 and leaves 0.5. All visible ticks at 98 are identical to the corresponding frozen 99-meter trace. These 16 extra replays provide 5,072 original observations. No new host comparisons or official passes are claimed for them.

## Why the grades stay open

The frozen cases have `primary_target=180` and `expected_move=181`. In `scripts/compare-roster.py`, `outcome` checks the exact observed move. Left-facing 100 and 500 inputs therefore remain `unreached`. Left-facing 99 inputs lack 181, but `check_controls` requires a matched 100-meter control and leaves the four rejections `unsupported`. Right-facing 99 inputs are `unreached` because 181 appeared when the case requested rejection.

A separate direction-aware test could check 181 or 182 according to the tested fighter’s facing, with the same command at 97, 98 and 100. That would distinguish the light laser from both Superlaser startups while preserving the original audit.
