# Painwheel takeoff and crouch transitions

The additional input panel contains 56 streams and 6,080 original ticks. It uses Painwheel mirrors and Filia, both player slots and both physical directions. The frozen W53 trace `ddd61772` differs on all 56 streams, with no restored-playback differences. These inputs are separate from the existing 1,080-case combat survey.

Forty-eight streams press one of the six aerial normals on tick 8, after four idle ticks and four held Up ticks. The original input sampler and move selectors enter the aerial attack during the immediate takeoff pass. W53 remains in JumpRise_N 71 and discards that fresh attack edge. The native first frames enter 133, 136, 139, 135, 138 or 141 according to the physical button. Every one has Y 32 and vertical velocity 30.5, so accepting the command must not integrate another rise.

Painwheel now uses the existing `animate_with_takeoff` helper. Its animation calls retain the existing Hatred Install opponent categories and trailing-threat output. The helper forwards optional animation context through both the first animation pass and the selected attack pass. Other callers keep their existing argument lists.

The remaining eight streams walk backward and then press Down. On tick 51 the original enters Crouching 23 and retains horizontal velocity for friction: the preceding magnitude 2.5 becomes 1, then zero on tick 52. W53 clears it before the movement update. The first difference is velocity; the compared position is unchanged in these camera-clamped fixtures. Painwheel's idle cleanup now lets Crouching consume the incoming velocity through the authored motion path. These eight original streams never display the requested Crouch 22, so they must retain their equal-action-miss grade after their frames match.

The original bank is keyed by `24e3538f35dbd96b3f5e4a6ff84bd37af326d7c53ebdd3a5709c86bb2dca10b3` under `build/.roster-reference`. Frozen reports and inputs are in `build/roster-takeoff-w53/painwheel`. The original installation is unchanged.

The source changes await a newly built trace. Reproduce the independent comparison with a fresh output directory, then run the focused fourteen both-facing takeoff and crouch checks:

```powershell
python -B scripts/roster_native.py --fast --jobs 1 --character painwheel --cases build/roster-takeoff-original/inputs.jsonl --build <snapshot> --out build/roster-takeoff-current
build/roster-current-release/painwheel-moves-test.exe runtime/data02 --takeoff
```

The focused tests also restore the fighter immediately before each transition and compare its resulting command and motion. A successful repaired panel should have 48 confirmed actions and eight fully matching original action misses, with all 6,080 ticks compared and zero rollback differences.

This panel does not complete the wider first pass. It adds no evidence for unmeasured flight-cancel boundaries, Hatred Guard interaction sequences, live combo-earned burst or OTG, complete team interruptions, or presentation.
