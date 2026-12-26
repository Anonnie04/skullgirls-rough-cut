# Painwheel Flight update milestone

This milestone is scoped to legal point Flight entry, directional control, normal exits, buffered manual cancellation, timed termination and landing. Install, hit-confirmed Flight cancels, live teams and presentation remain separate acceptance work. The sealed Scythe/C63 work is preserved in its own evidence receipt.

## Original update chain

`output/capture-audit/00498ae0.cpp` calls `FUN_00499980` once and repeats the complete update while actor `+0xE8` (slot `3A`) requests an immediate record. The real input sample and ordinary timers are not advanced again. `output/movement-audit/00499980.cpp` scans the authored conditions and links, enters selected definitions through `FUN_0049CDF0` / `FUN_0049D110`, and returns through `FUN_0049A7F0`. The native reference executes this selector and record chain for every immediate marker, using `0049876D..00498AB1` and `00499EF5..0049A1EC` before applying the selected record.

The former host callback scanned only attacks and reserve Flight. Point Flight therefore missed a buffered exit on its opening marker and evaluated its duration late. The private correction uses the existing `command()` / `enter()` interpreter path on every Painwheel immediate marker. This also lets a floor-contact manual end enter its authored `JumpLand` link during the same update; no timer or frame exception was added.

`FUN_004981D0` publishes absolute stage coordinates to actor slots `A0/A1` and floor contact separately. The existing world-motion conversion now covers Flight as well as attacks. Flight's related-entity Y operand receives the same absolute coordinate basis, with the incoming immutable opponent snapshot restored after the scan. An isolated controller without a related actor uses the existing grounded-dummy convention. Flight's authored ceiling calculation receives the declared stage ceiling. The movement pass publishes contact without replacing the authored Flying state with a forced landing move.

`FUN_00491B40` resolves category membership against the selected move. Painwheel now binds its authored current categories before record and tick interpretation, reusing the pattern already present in Annie, Fukua and other controllers. This makes the existing two-tick `j.WP_From_Fly` category variant run through the common interpreter.

## Native panel and preserved failures

`scripts/painwheel_flight.py` defines 156 legal controls, both player slots and facings, against Filia at spacing 1300. It includes ground and air entry, neutral plus eight directions, six normal exits and an aerial throw attempt, natural termination, and the manual-cancel buffer boundary. Every case runs through recovery; far attack exits are explicitly whiff controls. Both meter fields participate in the unchanged strict frame comparison. The fixture requires native entry, the requested motion or exit, no unintended contact, and recovery.

The original demonstrates that a two-punch edge on tick 8 expires before ground Flight opens; an edge on tick 9 is accepted on tick 18. The opening scan can enter manual end directly without displaying a Flying loop record. The timed control also reaches the authored end and returns to idle. All 156 original outcomes are complete over 66,160 ticks.

The baseline has 88 matches and 68 strict differences. The initial rescan-only candidate gains 24 passes, loses none, and retains 44 differences with exactly the same first divergent frames. Those groups are downward floor contact, airborne upward ceiling motion, and the self-category duration variant. The later incomplete world-context candidate and all subsequent reports remain preserved. A Unicorn host access violation interrupted the first native-generation process after 128 completed references; the unchanged fixture resumed from its atomic per-case cache and generated the remaining complete references in a fresh process. No partial reference was admitted.

The final candidate matches all 156 cases over all 66,160 ticks, with zero restored or reversed/order differences. Its saved verifier also passes. The final result, executable identities, source differences, saved reports and full-default receipt are recorded in `build/agent-painwheel/flight61/evidence.json` and `pins.json`. No comparator was changed.

The same final binary preserves all 20 Scythe controls (11,240 ticks), 56 armor controls (16,800 ticks), and 16 early-release/charged-block controls (4,800 ticks). The frozen 1,080-case survey retains all 173,144 gameplay agreements and zero restored differences, with its existing 968 confirmed matches, 104 equal original misses and eight unsupported missing-positive-control annotations. The survey still exits 2 for those annotations. The full default suite passes.

## Standalone default fixture

The standalone `specials()` test previously declared no stage: width, height and floor were all zero. Its airborne seed of 1000 also started above the original ground-target Flight soft ceiling. The corrected fixture declares a 1700-wide, 2000-high stage with floor 64 and a low airborne height of 200. Activation, climbing, reversal, hover, normal dispatch, meter and recovery assertions are unchanged. The full default suite passes on the corrected private runtime.

## Reproduction

```powershell
python -B scripts/painwheel_flight.py --build build/agent-painwheel/flight61/candidate --out build/agent-painwheel/flight61/complete-panel
python -B scripts/painwheel_flight.py --build build/agent-painwheel/flight61/candidate --out build/agent-painwheel/flight61/complete-panel --verify-only
python -B scripts/painwheel_scythe.py --build build/agent-painwheel/flight61/candidate --out build/agent-painwheel/flight61/scythe-complete
python -B scripts/painwheel_armor.py --build build/agent-painwheel/flight61/candidate --out build/agent-painwheel/flight61/armor-complete
python -B scripts/painwheel_armor_release.py --build build/agent-painwheel/flight61/candidate --baseline build/roster-c61 --previous build/roster-c58b --out build/agent-painwheel/flight61/release-complete
python -B scripts/roster_native.py --fast --jobs 1 --character painwheel --cases build/agent-coverage/p10/all.jsonl --build build/agent-painwheel/flight61/candidate --out build/agent-painwheel/flight61/survey-complete
build/agent-painwheel/flight61/candidate/painwheel-moves-test.exe runtime/data02
```

The next finite work is legal Nail/Buer/re-flight cancel and action-limit controls, Install-dependent resources and duration, then live team interruption and rendered/audio presentation. Original-only route probes under `flight61/cancel-routes-pilot` are retained as probes and do not certify those paths in the host. No full character acceptance is claimed.
