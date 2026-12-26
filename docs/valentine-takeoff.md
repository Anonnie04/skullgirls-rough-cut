# Valentine takeoff inputs

The first-airborne-frame comparison adds 56 inputs and 6,080 original ticks, separate from Valentine's frozen 1,168-input combat survey. Six aerial normals cover the mirror and Filia, both player slots and both physical directions. Eight additional controls walk backward before crouching. The frozen inputs and reports are in `build/roster-takeoff-w53/valentine`.

W53 trace `ddd61772` differs on all 48 aerial inputs. The first difference is tick 8, after four idle ticks and four held Up ticks. The original already enters the requested aerial normal; the host displays JumpRise_N 71 and discards the fresh attack edge. The original LP result is move 142, record 1, pose 368 and zero record ticks remaining. Both implementations have height 31 and vertical speed 29.5, so the input handoff must happen before the existing single motion integration.

The eight walk-to-crouch controls agree in full but do not separately display the requested Crouch destination in the original. Their `unreached` grades remain notes, with no intended-action credit. All 56 original traces complete and every restored W53 replay agrees with its ordinary execution.

`tick_valentine` now passes its existing command selector, meter-gated entry function and immediate meter-rescan callback through `animate_with_takeoff`. The authored launch marker publishes airborne stance before the additional command scan. This uses the same move-table links as ordinary input handling; poison, counter, vial, capture and Operation code is unchanged by this patch.

The character suite adds six normals in both facings. It checks the original first move, record, pose, duration and rise values, then restores the fighter immediately before the accepted input and compares 32 subsequent updates. A focused mode loads only Valentine's animation data:

```powershell
build/roster-current-release/valentine-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build build/roster-w55 --cases build/roster-takeoff-w53/valentine/inputs.jsonl --out build/valentine-agent/takeoff-w55
```

Use the rebuilt trace and the unchanged pinned exporter in the snapshot. Original bank `790a159f415d18c718f7eae9cab66d9917874cb09caa8f6dad071ee44cd3ebe0` remains reusable in `build/.roster-reference`. The input SHA-256 is `1c6a5a7ea338e5127e09459f155cdf45ddc7f5be80e30cb923c5d38098a045d2`. Keep the W53 report as the failing baseline. The corrected source requires a rebuilt-host replay before adding any matching cases to the ledger.

This comparison does not complete Valentine's wider first pass. Existing poison, counter, revival, cinematic and team measurements retain their individual scopes. Live combo-earned burst and OTG opportunities, full team interruption, unmeasured counter or revival boundaries, and presentation still need separate evidence.

The subsequent [loaded-vial tag controls](valentine-team-vials.md) verify a separate legal resource round trip and its restored host playback on a private integration candidate.

The [default-suite acceptance report](valentine-default-suite.md) records the later full default pass, original-backed fixture corrections, active reaction assignment fix and remaining acceptance queue.
