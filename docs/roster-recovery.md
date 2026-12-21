# Roll and burst comparisons

The [recovery runner](../scripts/roster_recovery.py) extends the Filia recovery inputs to the other 17 fighters. Each input starts at one installed source record. Only the dispatcher's starting state and the triggering condition are supplied. The original executes the input link, movement and contact. The Windows host runs the same controls through the practice tick and repeats them in reverse case order with a saved-state restore.

For each fighter the plan includes 192 inputs and 18,112 frames. There are 128 rolls across both knockdown postures, both directions and four recovery opportunities. A further 64 probes check the normal and always-safe bursts with punch and kick at close and long range. Each combination runs in both slots, in both physical directions and against the mirror and Filia. The runner resolves source, branch and displayed action from move names and verifies that the source actually contains the requested input link. A far burst must enter its action without hitting or blocking. A close burst must connect.

An audit of all 17 installed tables found 3,264 planned inputs. These fixtures exercise the response to a recovery opportunity. Building an infinite, exhausting undizzy, playing into a knockdown, and the remaining air dash after a guard require separate tests. The declared move for a roll is the displayed destination after its immediate branch.

## Evidence

The first Parasoul pilot confirmed all 128 rolls. All 64 burst attempts differed from the first tick. A scripted fighter was using the fallback burst while its live hurt record continued to advance. Letting the hurt record resolve its own links and contact cleared the motion differences. The trace still reported 22 extra eligible attack ticks after contact because it read the interrupted attack's latch. Reading the active burst's latch fixed the last 32 comparisons. The third pilot matched all 192 cases across 18,112 frames, including 32 actual contacts and 32 intentional misses. The saved reports are in `build/roster-recovery{1,2,3}/parasoul`. The optimized W50 build independently repeated all 192 Parasoul successes with no restore differences. Its reports are under `build/roster-recovery50/parasoul`.

The separate from-neutral Filia sweep showed the defender's old Stand record during impact at tick 16. The first original motion was on tick 30. Installing the scripted defender's reaction record on impact restored the forward recovery at tick 74. The [from-neutral controls](parasoul-followups.md) now test a live sweep separately.

### Later checks

On W50 the same 16 close mirror bursts for both Peacock and Umbrella lost velocity at tick 58. The first Stand record was correct on tick 57. The original continued moving by 9, 7.5, 6, 4.5, 3 and 1.5 units. On the host the next grounded tick reset both velocities. Preserving horizontal momentum on a running Stand record restored all 192 cases per character in `build/roster-friction`. Binding the installed defaults before entering the requested recovery state also restored 32 Painwheel burst branches. The ordinary animation path already binds these values before play.

[Conditional burst checks](../scripts/roster_recovery_contacts.py) reuse the original contact predicate packer for Ms. Fortune and the full child scene for Valentine’s Wait and Slice scripts. Those are separate original banks. The [audit](../tests/roster_recovery_test.py) compares the full measured prefix of each prior trace and rejects losses of confirmed actions. Keep any remaining unsupported state separate from a missed action.

## Optimized W52 result

All 3,264 inputs matched on `3873f44c`. The paired check covered 307,904 frames, including 297,184 observations already present in the earlier native banks. All 2,176 directional recoveries, 544 close bursts and 544 far bursts reached their intended outcomes. None stopped early or differed after rollback.

For Ms. Fortune the full on-contact list had to run in the original against the victim's category. For Valentine the original Slice controller writes to a bit on the owner and cannot be treated as a local visual. The revised reference measured the previously missing 10,720 samples without changing an older one.

Marie’s forward rolls exposed a different issue on W51. The original uses absolute stage height to evaluate the repeated A1 adjustment. On tick 11 the displayed height was 10.521743774414062 in the original and approximately 10.5217361 on the host. Reading A1 in stage coordinates before integration fixed all 32 cases. The comparator remains unchanged.

## Reproduction

The first two commands generate and check the plan without running either combat simulator. The next pair replay the current matrix and check the previous original prefixes. To regenerate those earlier banks separately, run `scripts/roster_recovery.py` with the same replay options and a distinct output directory before executing the extended run. A nonzero exit from the earlier fixture is expected on the unsupported contacts, which remain visible in that report.

```powershell
python -B scripts/roster_recovery.py --plan --build build/roster-w52 --out build/roster-recovery-plan
python -B tests/roster_recovery_test.py --plan --reports build/roster-recovery-plan
python -B scripts/roster_recovery_contacts.py --fast --jobs 1 --batch 192 --resume --build build/roster-w52 --out build/roster-recovery52
python -B tests/roster_recovery_test.py --build build/roster-w52 --reports build/roster-recovery52 --before build/roster-recovery3 --require-match --evidence build/roster-recovery52/evidence.json
```

Use the paired executable from the specified checkpoint. The [first-pass review](roster-first-results.md) validates the recorded simulator hash and each recovery report digest. The actual route into a recovery condition is checked separately. The first sample in these fixtures is deliberately a dispatcher.
