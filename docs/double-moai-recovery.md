# Double: Moai expiry and renewed control

The Moai recovery panel starts from the frozen W57 neutral commands for standing and jumping Gradius Moai. It adds full playback through natural mode expiry, a fresh jab on tick 760 and that jab's recovery. Each family covers Double and Filia as opponents, both player slots and both physical directions.

The 48 requested timelines contain 43,200 input ticks:

- Sixteen idle five-bar activations continue through the full mode duration.
- Sixteen five-bar activations hold LP after the frozen prefix, release it on tick 750, and press it again on tick 760. The original must actually select its firing records and later accept the fresh jab.
- Sixteen otherwise identical idle controls start at 499 meter. Each has an explicitly paired 500-meter control. The original must reject Moai and still accept and recover from the later jab.

No mode, shot, recovery state or successful command is assigned by the fixture. It checks the independently measured original for the activation, Moai_Loop, natural expiry exactly 480 ticks after loop entry, fresh s.LP on tick 760 and a complete return to Stand. An original miss keeps its own outcome error even when all gameplay fields agree. Incomplete native traces and restoration differences remain failures.

## Verified on C59

Trace `7f45b7b2` matches all **48 timelines through 43,200 ticks**, with no original stops, missed milestone outcomes or restored-execution differences. The separate saved verifier reconstructs the complete result and exits zero. All five offline control, scope and outcome tests pass.

Standing Moai enters its loop on tick 95 and returns to Stand on tick 575. The jumping command reaches those states on ticks 108 and 588. All 16 held-fire cases produce three original unblocked hits. Every one of the 48 cases accepts the fresh jab on tick 760 and returns to Stand on tick 788. All 16 499-meter attempts reject Moai; the airborne attempt can legally choose an aerial normal from the same buttons, and that original fallback is retained.

The completed milestone report is `build/agent-double/moai-c59/report.json`; its raw full-field comparison is `build/agent-double/moai-c59/raw/double/report.json`. Original bank `739185237ed4f1f64c2a68829f578ef08e2b048ee570eba01eeb1172679544b8` remains in the shared reference cache. No runtime patch was necessary for these measured paths: the implemented change extends their independent original observation beyond the previous child stop.

The old combat survey ends at 318 standing ticks or 326 jumping ticks. The new comparison retains those exact input prefixes in both funded variants and verifies every prior original observation, totaling 10,304 overlapping prefix ticks. These measurements remain separate from Double's frozen 1,080 combat inputs.

## Native extension

The ordinary original fixture stops before Double's interactive Moai children. `double_moai_native.py` is a separate opt-in adapter for authored point requests to children 74–79 during moves 218–229. It sends those unchanged requests through the existing paired child registry. That registry runs the original spawn placement, record clocks, scripts, contact tests, hitstop and destruction; no host frame or expected result is supplied to it. The adapter's source and the real registry dependencies appear in the reference hashes, including `spawn/roster_spawn_scene.py` and `spawn/roster_entities.py`.

The new adapter does not change historical runner behavior or replace an old native reference. Existing original banks retain their own keys. The maintained saved verifier reconstructs every gameplay comparison from the compressed original, saved ordinary host stream and saved restored stream. It also checks the funded rejection controls, complete matrix, source identities, frozen prefixes, binary identity and report totals.

```powershell
python -B scripts/double_moai_recovery.py --build build/roster-c59 --out build/agent-double/moai-c59
python -B scripts/double_moai_recovery.py --build build/roster-c59 --out build/agent-double/moai-c59 --verify-only
python -B tests/double_moai_recovery_test.py
```

Use a new output folder and the corresponding immutable build for later revisions. `report.json` carries the actual result and per-input original grades; the raw comparison is in `raw/double/report.json`. A generated matrix alone is not a passing report.

This milestone measures point gameplay and the consequences of the native child actors. It does not compare rendered child pixels, audio, every child trajectory, arbitrary firing sequences, premature explosion, transformations, Catellite, Puddle, live team persistence or additional opponents. Those remain separate acceptance work.
