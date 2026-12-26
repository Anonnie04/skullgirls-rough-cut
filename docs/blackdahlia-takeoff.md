# Black Dahlia takeoff inputs

The additional W53 panel in `build/roster-takeoff-w53/blackdahlia` contains 56 inputs and 6,080 complete original ticks. Mirrors and Filia, both player slots and both physical directions are present. Forty-eight first-airborne normal inputs differ at tick 8: the original selects an aerial normal while W53 keeps JumpRise_N and loses the input. Eight walk-to-crouch inputs have fully identical observations without reaching the requested visible Crouch state. Their original outcome grades remain notes. All restored host runs agree with their forward runs.

The point driver now reuses `animate_with_takeoff`. Its ordered command scan retains the original Normals dispatcher, including the dispatcher's script writes and trailing threat. The existing meter/reload rescan and its trailing-threat pointer are passed through both animation calls. The installed move records continue to supply ammunition changes, random choices, entry impulses and subsequent movement.

The twelve focused regressions cover all six normals in both directions and compare 32 subsequent updates after restoring the preceding fighter state. They check original move, record, pose, remaining ticks, height and velocity, then movement, ammunition/script variables, bits, team variables and random state throughout the restored continuation. Native record indices are zero-based: LP reaches record 4 and HK record 2; the other four reach record 1. HK enters at height 11.599998474121094 and velocity 11.183333396911621. The other five enter at height 29 and velocity 27.33333396911621. All 48 pinned original first-frame observations were checked against these expectations.

The original bank is `98aa89447e82a5acdc4119273a5e712e3b4fd823e6b856c0dc86a76b0223ae0b`; the input digest is `c307495473de516159588d67a1cf559e9e4131f5614c8f4a42b188b595426ca4`. Original files and the failing W53 report remain intact.

The W55 native replay in `build/roster-takeoff-w55/blackdahlia` agrees on all 56 complete inputs: 48 confirmed comparisons and eight equal original misses, over 6,080 ticks with no restored differences. Its separate focused C++ test exposed a fixture setup error. That mode bypassed normal match setup and retained the menu's default floor of zero, while the original panel uses a world floor of 64. The shared floor step computes `(origin + dy) - floor` in binary32. HK's entry displacement of 11.600000381469727 therefore produces height 11.600000381469727 at floor zero and the measured 11.599998474121094 at floor 64. The focused fixture now sets that original floor and restores the caller's floor afterwards; its native expected values and runtime code are unchanged. Preserve the failing W55 executable and recompile the focused target before recording a pass. Repeat the native replay in a fresh output directory for the final build:

```powershell
build/roster-current-release/blackdahlia-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build <final-snapshot> --cases build/roster-takeoff-w53/blackdahlia/inputs.jsonl --out build/blackdahlia-agent/takeoff-final
```

Use the unchanged original extractor when retaining the pinned cache. Expected corrected results are 48 confirmed comparisons and eight fully matching original misses, with no restored differences. These checks do not complete the wider counter/empower, secondary projectile, ammunition presentation, team or DHC requirements. The earlier 1,216-case combat survey retains its separate scope.
