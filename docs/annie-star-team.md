# Annie Star Power across regular tags

The new legal-input panel earns Star Power from neutral, tags from Annie to Filia, and tags back to Annie. Eight contexts cover both absolute player slots, both directions, and an Annie or Filia opponent. No gauge, successful tag, manager or reaction is installed by the input fixture.

The original owner/manager controls confirm all eight contexts across 7,264 ticks. They use the installed Star Power command, original child 23 clocks, the original regular-tag stage prefix, and original camera-edge calls for the offscreen actor. Child 17 and the palette-only child 24 are outside this resource observer. The latter's nonlocal writes are restricted to presentation slots `9:9a..9d`; they are not silently classified as resource writes. This is an original owner/child and handoff control, with a declared limit on complete collision-stage scheduling.

The original gauge is 95.79386901855469 before the first tag. It remains unchanged on the bench with one living manager, then reaches 81.86602020263672 after returning and continuing to tick 907.

## Proven resource loss and private correction

The C61 source was copied only after checking every normalized hash against `build/roster-source61.json`, aggregate `4b4240ed2355eb5654e7e457e4747e23c9cc0516b2c01b7988bc9b881840816c`. A separate manifest pins 133 raw source, observer, support-object and library files. The shared source and shared build were not edited.

The private C61 observer completes all eight host round trips but returns with gauge zero and no manager. The saved bench owner had retained the earned gauge. The fresh Annie playback did not restore the fields that the still-living manager owns, so that manager observed zero and destroyed itself.

The private correction restores manager-owned slots `63..65` while child 23 is alive and preserves only its original owner flag 64 in slot `8f`. It reuses the existing effect-owner snapshot and command-latch restoration. It does not create a manager, reset a timer, change gauge arithmetic or adjust a tag boundary. The installed manager initializer supplies flag 64; the installed manager scripts own these resource slots.

| Check | C61 copy | Private correction |
| --- | ---: | ---: |
| Legal Star Power acquisition | 8/8 | 8/8 |
| Complete host tag return and recovery | 8/8 | 8/8 |
| Preserved positive gauge and living manager | 0/8 | 8/8 |
| Normal/restored full post-activation trace equality | 8/8 | 8/8 |
| Exact final gauge against native stage-prefix control | 0/8 | 0/8 |

Each restored host replay checks all 601 post-activation ticks plus its final simulation checksum. Across the eight contexts this is 4,808 distinct observed host ticks; forward and restored executions are overlapping observations.

The exact bounded resource-resume check is separate from final timing: the patched host resumes at tick 591 from 94.24633026123047 to 94.20664978027344 in move 499. The native manager makes that identical binary32 step at tick 596 in the same move. The validator records both absolute ticks rather than aligning or relabelling them.

The private patch is `build/annie-acceptance/source61-star-fix/annie-star-owner.patch`, SHA-256 `b166ce2ab397f6e492b8bf14822851d2ea7597f8b853651824579cc006236c4e`. It passes `git apply --check` against the current shared tree. Integrating and rebuilding it remain the integration owner's responsibility.

## Strict scheduling difference

The same absolute input masks request tags at ticks 307 and 557. Native prefix controls switch the active role on those ticks. The host switches at 346 and 591. Annie therefore receives 39 additional active updates before leaving and returns 34 ticks later, leaving five additional manager drains. The corrected host ending is 81.66761779785156. All eight final-gauge comparisons remain **different**.

In the native control, outgoing Annie enters 493 on 307, reaches offscreen idle 518 on 378, returns through 498 on 557 and 499 on 558, and reaches Stand on 645. The host displays 491 on 307, 493 on 308, a visible departure on 346, returned entry 499 on 591 and Stand on 678. The saved `timing-receipt.json` records these observations for every context.

The native prefix is not a complete original collision-stage scheduler. Its earlier role publication alone cannot justify moving a runtime boundary. Per-manager freeze counters are not part of this observer. The final gauge comparator stays strict; no gauge adjustment is proposed to conceal the difference.

## Evidence and reproduction

- `build/annie-acceptance/native-full/report.json`: eight original controls, 7,264 ticks.
- `build/annie-acceptance/source61/inputs.json`: raw C61 source/library pins; observer `610a93e5`.
- `build/annie-acceptance/source61-star-fix/inputs.json`: private patch and raw patched-source pins; observer `23e900ca`.
- `build/annie-acceptance/baseline61/comparison.json`: eight resource losses and eight strict final differences.
- `build/annie-acceptance/patched61/comparison.json`: eight bounded continuity matches and eight strict final differences.
- `build/annie-acceptance/timing-receipt.json`: identical-input request, handoff, departure and recovery clocks.

```powershell
python -B scripts/annie_star_team.py --out build/annie-acceptance/native-replay
python -B tests/annie_star_team_test.py --reference build/annie-acceptance/native-full/report.json --host build/annie-acceptance/source61-star-fix/annie-star-team.exe --host-manifest build/annie-acceptance/source61-star-fix/inputs.json --out build/annie-acceptance/patched-replay
python -B tests/annie_star_team_grader_test.py
```

The strict comparison command exits 1 while the final gauge differs. `--allow-differences` permits inspection of that recorded failing comparison without turning it into passing evidence. Three offline grader tests verify this separation, restoration requirements and complete frame sequences.

## Finite acceptance queue

`scripts/annie_move_coverage.py` produces `build/annie-acceptance/move-coverage.json`. On the C60 point report it inventories 582 root moves, 145 input destinations, 14,286 ordered input links and 1,324 distinct serialized conditions. Fifty-eight destinations have explicit positive targets; 43 have positive displayed examples. The 102 without positive display remain individually listed, with source indices, candidate ordinals and context operands. Native team selections add context examples without claiming an ordered link from its visible successor. The earlier residual queue has 72 destinations: 20 movement, 18 recovery/burst, 13 team, ten defense, four kara/snap, three intro, two other follow-ups and one each for normal and assist dispatch.

Remaining acceptance milestones are explicit:

1. Finish original full regular-tag scheduling, including owner and manager pause clocks, before closing the eight exact ending differences.
2. Check Star Power through full assist, guard-switch and DHC recovery, including resource changes when the mode is interrupted.
3. Exercise post-return Star Cancel, both deactivation entries, and the manager's hit-dependent resource branches with legal controls.
4. Complete the listed move/source/context controls, preserving original misses and internal-state distinctions.
5. Compare the dedicated Star Power HUD, palette/overlay presentation, intro choices and audio against original observations.

Annie's full acceptance remains open. The resource-loss correction does not close the scheduling, move inventory or presentation milestones.
