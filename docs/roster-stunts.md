# Stunt Double after the selector

The [entry probe](../scripts/roster_stunts.py) follows the incoming teammate from the original offscreen command through the first record of the configured assist. The earlier [team selector](../scripts/roster_team.py) checks only the first accepted action, slot and meter. These suites share inputs and their counts must stay separate.

## Setup and scope

Each fighter has a three-member mirror team facing either itself or Filia. The outgoing point begins in standing blockstun at X 1,500 facing right or 2,250 facing left. The enemy is stationary at a gap of 780. At tick 4 the player presses forward and the medium or heavy punch-and-kick chord. The incoming teammates use the first and second practice assist choices. The host uses an offline match configuration for those choices. It opens no network session.

Both player assignments and both directions are checked for each of the two reserve slots. For each setup, 99 meter checks rejection across seven neutral and command samples. The 100 and 500 controls follow the entrance through the first assist update. This gives 16 negative and 32 positive trials per fighter. Positive runs check the pending and active slot and exact meter on every tick. Once active, the incoming fighter also reports move, pose, X, Y, local horizontal velocity, vertical velocity and facing. A second host execution reverses order and restores snapshots before the command and during both the wait and jump when applicable.

The original selector evaluates the two candidates separately against the same block and meter inputs. At handoff the fixture installs the outgoing point, the selected reserve and the opposing point in the original team order. It requires the pending slot and active marker to agree. The replay runs the original stage from `0058D4FB` through the call to `005A6A90`, stopping at `005A6C9D` after the active marker, opponent pointer and meter transfers. The isolated setup excludes diagnostics, sound and copying an already-populated effect map. The command starts with no prior assist effects. The [independent regression](../tests/roster_stunts_test.py) starts the selector directly through `005A6E98` to verify that the first entry record is chosen on the same tick as the switch.

As in the existing reserve-super checks, the hidden launch record uses declared viewport edges. The observer samples the two edges before the launch displacement. The input JSON and reference key include both values. A changed environment on the subsequent ordinary or restored run is an error. The remaining observations are computed by the original routines and supplied move records. This checks movement under the specified limits. It does not establish the correctness of the camera, the outgoing actor's complete retreat, entry from a burst, interruption by an opponent, or the entire assist after dispatch.

## Parasoul evidence

- At tick 4 the offscreen actor enters `AlphaCounter` 523 and debits exactly 100 from the outgoing point. A single 15-tick record keeps the entrant hidden through tick 18.
- On tick 19 marker 2 writes the selected reserve number to slot 93. The team transfers the residual meter, clears the outgoing point flag and retargets the opponent. The same update enters `DHC_OffscreenIdleEnd` 532, then `DHC_Leap_Prep` 533.
- Tick 21 places the hidden body 2,000 units above the floor. Tick 22 resets its height. The leap reads the view edges on tick 23. The original sums the height increments in stage coordinates. On tick 24 the observed height relative to floor 64 is 316.6666564941406.
- In the right-facing Parasoul versus Filia check, the remaining height on tick 44 is 0.00000762939453125. The loop still runs on tick 45, then the landing animation plays on ticks 46 and 47. Using a floor-relative sum during the hidden records prematurely selected the landing in the first host trial.
- On tick 48, `DHC_EndBranch` 531 selects `AlphaCounter_ToAnim` 524 and reaches `Assist_Called_DoAction` 504. The measured ordinals are 36 and 46 for light and medium Napalm Shot. Their first update earns 2.5, leaving 2.5 or 402.5 in the positive trials.

## W51 results

The W51 trace build `bd56407e` matched all 816 controls across 28,208 observations in `build/roster-first51/stunts`. All 272 trials at 99 meter remained in the inactive selector for seven samples. Each of the 544 positive trials debited 100 at tick 4, transferred the active slot at tick 19 and reached the chosen assist through the original branch. Parasoul, Cerebella, Eliza, Beowulf, Robo-Fortune and Black Dahlia produced 49 samples per positive trial. The other eleven entrants produced 48. All 17 reports used fresh original traces and reversed host replay with snapshot restoration.

## Reproduction

```powershell
python -B tests/roster_stunts_test.py --dump "$build/skullgirls-foit-dump.exe"
python -B scripts/roster_stunts.py --build $build --out "$run/stunts"
```

Add `--character parasoul` to isolate her 48 cases. Use a separate output directory for a filtered run. The roster-wide trial uses all 17 fighters, with Parasoul, Peacock and Umbrella first. The output records an independent native trace file, inputs, dependency hashes, first differences and any unresolved transitions for each fighter.
