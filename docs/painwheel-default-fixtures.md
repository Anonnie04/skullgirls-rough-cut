# Painwheel default fixture milestone

The complete default `painwheel-moves-test` passes against the privately copied C61 runtime after declaring fixture positions before `reset_practice()`. The same private runtime and the previous test reproduce `Combat s.WP facing=0 captured=0`. No damage, capture, recovery, artwork or projectile-travel assertion was removed or reduced.

The old combat fixture reset at the preceding starts and then teleported the two bodies. That left the camera and preceding body geometry initialized from different positions. The corrected fixture declares the existing 118 spacing before reset: `{760,878}` when facing right and `{940,822}` when facing left. Reset initializes facing and the asymmetric camera boxes together. The test asserts that facing instead of overwriting it. The two projectile fixtures similarly declare their existing wide spacing before reset.

## Sealed host results

`build/agent-painwheel/default61/src` matches every normalized `src/` hash in `build/roster-source61.json`. The aggregate manifest is `4b4240ed2355eb5654e7e457e4747e23c9cc0516b2c01b7988bc9b881840816c`. The source, static libraries and auxiliary objects were copied from `build/annie-acceptance/source61`; the shared C62 runtime was not used.

| Artifact | SHA-256 | Result |
| --- | --- | --- |
| `default61/painwheel-baseline61.exe` | `f70615c92d9fce7b982f8f7ca13d6460d9fb808be37d77884d098a47f3a08436` | Previous default fixture fails at the reported jab |
| `default61/painwheel-moves-test.exe` | `7e52616a6dcfde10c9e7951915782618f18dc14150dcd16f0f99eeffe23e24f1` | Entire default suite passes |
| `painwheel-default-starts61.patch` | `af612c0c63cfb682fbc46ba07632eead412ec2bb22c58f88c7a4bf663ddf4af7` | Test-only patch handed to the common build owner |

The full default invocation covers both facings of commands and specials, Training integration, takeoff and crouch, movement and defense, team playback, seeded charge and armor, all 32 prepared combat cases, projectile rendering and independent Stinger travel. Its seeded armor and team assertions retain their original scope; passing them does not certify legal armor interruption or the full six-actor stage.

## Original legal contact controls

`build/agent-painwheel/default-contacts61/inputs.jsonl` contains eight legal Painwheel-versus-Filia jab cases: both players, both facings and spacing 95 or 118. Each supplies four neutral ticks, one LP press and 200 neutral ticks, with meter 500 for both sides. All eight achieve the intended hit and match the original over all 1,640 ticks, with no restored-playback difference. This establishes that the original can hit the declared 118 spacing; a missing original contact was not assumed.

The native replay's host is sealed C61 `filia-trace.exe`, SHA-256 `2187c3714e060bcafa69624a72d08db6efdbeec07591018160634d5dc3ddce05`. The report pins the original executable, FOIT data, dumper and helper code. The original executable SHA-256 is `c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

## Prepared reference provenance and its limits

The separately pinned preparation probes call the original `FUN_0049CDF0(actor,1)` after allocating the paired actors. They seed source moves `112,114,117,127,135,182,183,184,185,187,189,222,225,236,146,159`, both facings, followed by 900 neutral ticks. Sources 135, 225 and 159 place both actors 450 above the native floor. These are prepared-state probes, not legal command sequences.

The paired native reference currently requires its floor of 64 and stage width 3750. The default host fixture uses floor 145 and width 1700. An attempted floor-145 reference stops explicitly with `projectile camera requires floor 64`; that failed probe is preserved. Thus these prepared records are not asserted to be identical to the default host setup and are not a full host/native frame comparison.

Thirty prepared native probes complete with positive damage and recovery to Painwheel idle 21. This includes six special capture continuations for sources 185, 187 and 225: the contact hook selects the native capture, and the existing `_Throw` handler checks the victim's selected native stun definition, advances the original selector, attaches/releases the victim and applies original damage. Both ordinary throws also capture, release and recover. The unextended probes and their original capture stops are preserved alongside the continued records.

Both prepared source-189 probes miss, dealing zero damage through recovery. They receive no positive contact coverage credit even though the default host assertion passes.

An additional legal-input panel removes the preparation ambiguity for grounded source 189. Four close-118 QCF-HK controls, both players and facings, use the standard paired replay's identical stage context. All four differ first at tick 19: original Painwheel remains in 189 with no captured victim; C61 enters 190 and sets holding. Positions, heights and active descriptor agree at that tick. All 2,248 ticks are checked through recovery, with no restored-playback differences. The original reaches the requested move but records no hit. These failures are preserved in `build/agent-painwheel/legal-scythe189-c61/replay/painwheel/report.json`.

`FUN_0049e470` selects a descriptor response using victim stance, support and vertical velocity. Source 189 authors response 0 for grounded targets and response 3 for airborne targets. The current point dispatcher has no Painwheel response-zero filter before attempting its scripted grab successor. This is a concrete remaining contact-dispatch gap; the passing default's grounded source-189 damage assertion must not be presented as native parity. A correction needs a legal, original-positive airborne control as well as the retained grounded misses.

`build/agent-painwheel/default61-evidence.json` pins the tests, binary identities, response files, copied link inputs, raw prepared banks, one-off probe scripts and native dependency hashes. It records the positive probes and the two misses separately. These prepared probes do not change the legal eight-case result.

## Reproduction

```powershell
build/agent-painwheel/default61/painwheel-baseline61.exe runtime/data02
build/agent-painwheel/default61/painwheel-moves-test.exe runtime/data02
python -B scripts/roster_native.py --fast --jobs 1 --cases build/agent-painwheel/default-contacts61/inputs.jsonl --build build/roster-c61 --out build/agent-painwheel/default-contacts61/replay
python -B scripts/roster_native.py --fast --jobs 1 --cases build/agent-painwheel/legal-scythe189-c61/inputs.jsonl --build build/roster-c61 --out build/agent-painwheel/legal-scythe189-c61/replay
python -B build/agent-painwheel/default-prepared61.py
python -B build/agent-painwheel/default-captures61.py
```

The first command intentionally fails; the corrected default and the legal jab replay succeed. The legal Scythe diagnostic intentionally returns 1 with all four preserved differences. The two preparation scripts are reference probes, with their outcomes and limitations above. Their bytes are explicitly included in the evidence receipt. These one-off scripts write fixed artifact paths; preserve their existing banks before reproducing them. Use fresh output paths for further maintained replay panels.

## Finite remaining acceptance queue

1. Correct source 189's grounded false capture using the original response selection. Add legal, positive rising/falling target controls and preserve all four grounded misses; require full contact/recovery and restored playback.
2. Inventory and exercise finite Flight entry, directional changes, cancel destinations, air action limits and landing, in both facings and player slots.
3. Exercise Hatred Install meter/resource transitions and its authored attack modifiers. Extend armor coverage to exhaustion, multiple absorbed hits, sweep/throw interruption and other armored moves.
4. Validate Painwheel as point, reserve and assist in full live team contact, including tag/assist interruption, damage/resource persistence and restored playback.
5. Check rendered Flight, armor/Install, capture, projectile and team presentation in those live contexts, including audio requests and camera history.

The test-fixture correction is complete. Full Painwheel acceptance remains open.
