# W37 gameplay comparison

Windows trace `617a5a52` used the W36 inputs and original observations. This table follows only the **982 replays with a measured difference on W36**. The 148 already incomplete references remain separate. The [gameplay ledger](../CHARACTER_PARITY.md) includes the entire set. The [gameplay index](roster-open.md) gives examples. The full queue is in `build/roster-issues.json`.

**356 inputs now agree through completion**. Another four agree up to a capture that the original replay cannot follow. A later first difference is a subset of “Still different”. It earns no credit for a full match.

| Fighter | W36 differences | Full matches gained | Incomplete | Still different | First difference later |
| --- | ---: | ---: | ---: | ---: | ---: |
| Annie | 76 | 48 | 0 | 28 | 0 |
| Beowulf | 94 | 34 | 0 | 60 | 0 |
| Big Band | 68 | 0 | 0 | 68 | 0 |
| Black Dahlia | 34 | 18 | 0 | 16 | 0 |
| Cerebella | 44 | 20 | 0 | 24 | 0 |
| Double | 72 | 44 | 0 | 28 | 16 |
| Eliza | 80 | 24 | 0 | 56 | 0 |
| Fukua | 32 | 32 | 0 | 0 | 0 |
| Marie | 50 | 0 | 0 | 50 | 0 |
| Ms. Fortune | 120 | 48 | 0 | 72 | 0 |
| Painwheel | 100 | 8 | 0 | 92 | 24 |
| Robo-Fortune | 40 | 0 | 0 | 40 | 0 |
| Squigly | 48 | 48 | 0 | 0 | 0 |
| Umbrella | 12 | 8 | 4 | 0 | 0 |
| Valentine | 112 | 24 | 0 | 88 | 0 |
| **Total** | **982** | **356** | **4** | **622** | **40** |

## Umbrella first

The mirror j.HP block now enters the regular grounded guard loop on tick 64. When j.MK chains to j.HK, the descending reaction still has its airborne flag on tick 70 even though the previous movement step reached the floor. The defender enters move 295 with vertical velocity −8. During the s.HK crossover the first WalkFwd marker evaluates the turn on the old facing. The four mirror s.HK blocks match through tick 35 and stop in the original on tick 36. They join the existing incomplete captures. Slots and initial directions were checked separately.

## Shared timing changes

- On landing, guard entry and blockstun recovery follow the state available to the original action scan. The visible move can change immediately after an attack marker advertises a threat.
- An impact that touches the floor can still select the airborne incoming script. The first impact record can also replace both velocities before stop, as in Annie’s crouching heavy punch. Black Dahlia's standing heavy punch uses the code 20 airborne response.
- A held attack record can change its duration or run a script on every tick. Squigly’s Rising Dragon spends its counter while rising. Double's s.MP jumps to record 16 after contact. Ms. Fortune’s j.MK reads contact when the freeze ends. Fukua’s Super Drill Kick replaces the 350 damage descriptor with 400 at tick 72.
- Valentine’s s.MK saves its contact count before the duration variant is tested. The original reports −1 ticks left on the expired record at ticks 36 and 41. The playback stores the signed overrun separately from the nonnegative scheduling counter. The trace reports it and the rollback checksum includes it.
- Immediate markers can grant meter before another command scan in the same tick. The comparison keeps the original outcome labels for Beowulf, Eliza, Fukua, Ms. Fortune and Painwheel. It counts a match only when all observed fields agree for the entire replay.

## Improvements that still need work

Double's Rush Hour car disables movement clipping while the camera continues to follow the two points. The airborne response and camera corrections move the first visible difference in the right-facing P1 mirror from tick 141 to tick 223. The victim's horizontal position still differs.

Painwheel's Super Spin Dash advances the charge and roll scripts on held records. Its right-facing mirror now agrees past the earlier charge error on tick 16. The victim still moves too early on tick 125. The first hit in Crawl now follows its meter-funded command, but later contact eligibility still differs.

## Independent diagnostics

The paired reference writes an absolute origin distance into slot 14. In the supplied executable, the path from `004981D0` through `004983DA` instead derives signed separation from transformed body edges. The [body gap probe](../scripts/roster_body_gap.py) replays the point selector using two scratch actors and copies out only that operand. A control executes the same instructions without publishing the operand and must reproduce every frozen observation.

Of 48 diagnostics across 6,768 ticks, all 16 Annie s.LK cases and all 24 Eliza c.HP cases agree with the alternate measurement. Eight Valentine heavy Alpha Blade cases still differ. For example, the right-facing P1 mirror now first differs at tick 38 instead of 41. The different operand changes command timing. A wider review of body geometry and command order is needed before changing the reference. **No diagnostic result changes a W37 grade.**

For Ms. Fortune s.MP, the first impact leaves fractional life. A separate probe of the original settlement instructions at `0049B5D4` through `0049B61A` produced 16 full matches on the W36 pilot. Its local evidence is in `build/agent-coverage/p12/life16-results.json`. No rounding change was made to the game or frozen observations.

## Verification

The [record timing regression](../tests/roster_record_timing_test.py) checked 216 fixed inputs over 44,432 frames from both slots and facings in mirrors and against Filia. All 208 full comparisons and all eight s.HK capture prefixes agreed. The eight prefixes remain incomplete. The independent diagnostic writes only its own JSON file.

```powershell
python -B tests/roster_record_timing_test.py --reports build/roster-full37 --build build/roster-w37
python -B scripts/roster_body_gap.py --reports build/roster-full36 --build build/roster-w37 --out build/roster-p10-dev/body-gap37.json
```
