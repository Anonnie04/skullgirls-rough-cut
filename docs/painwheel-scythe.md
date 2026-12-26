# Painwheel high Scythe response and capture correction

The privately sealed C61 candidate corrects grounded high Scythe false captures and reproduces accepted airborne captures on the original contact tick. Shared integration and its rebuilt verification are separate steps. Full Painwheel acceptance remains open.

## Original behavior and implementation

The four legal close-118 QCF-HK counterexamples preserved in `build/agent-painwheel/legal-scythe189-c61` first diverge on tick 19. Both implementations have the same positions, heights and active descriptor; the original remains in source 189 without contact, while C61 incorrectly starts capture 190.

`FUN_0049e470` selects the authored response from the victim's stance, floor support and vertical velocity. Source 189 has grounded response 0 and airborne response 3. The correction checks Painwheel's selected response before creating a contact, using the existing point grounded/vertical context. Rejected contact therefore never reaches hit stop, confirmation, hit count, contact meter or capture handling. Painwheel still receives its authored move meter gain: at initial meter 100, a whiff ends at 102.5, with the opponent unchanged at 100.

An accepted 189 catch previously used the fallback scripted capture, which delayed the immediate catch record. The correction admits exactly `s.Scythe_H` → `s.Scythe_H_Hit` to the existing `begin_standard_throw` / `start_authored_grab` controller. That controller already handles authored attachment, victim records, independent damage, release and recovery. No separate capture timeline or damage constant was introduced.

The native fixture's scoped `painwheel_scythe_reference.py` runs only after the original `004A0F82` capture hook. It checks reciprocal native attachment links, then reuses `_Throw`, including its original victim-definition check, immediate selector, attachment, damage and release calls. It requires successor 190. The fixture explicitly hash-pins this helper and adds both meter fields to the unchanged strict per-frame comparison. The general roster reference and its prior banks are unchanged.

## Legal panel

`scripts/painwheel_scythe.py` contains 20 legal Painwheel-versus-Filia controls at spacing 118 and initial meter 100 for both sides. Every family runs both player slots and facings for 562 ticks.

| Family | Inputs and native witness | Cases |
| --- | --- | --- |
| Grounded miss | QCF-HK on ticks 4–6; no target input; no hit, block or capture; full recovery | 4 |
| Rising high | Target holds up on ticks 0–5; native catch at tick 19, height 332, vertical speed 8 | 4 |
| Rising low | Target holds up on ticks 12–17; native catch at tick 19, height 119, vertical speed 26 | 4 |
| Takeoff boundary | Target holds up on ticks 16–21; native catch at tick 20, height 32, vertical speed 30.5 | 4 |
| Falling | Target holds up on ticks 0–5; QCF-HK delayed 20 ticks; native catch at tick 39, height 207, vertical speed −22 | 4 |

All 20 candidate outcomes match over all 11,240 ticks, including meter, active descriptor, eligibility, hit counts, victim playback, attachment positions, life and recovery. Restored and reversed execution match exactly. Each of the 16 positive controls captures once, deals 1,400 damage, releases and returns to the two native idle moves. The four negatives preserve life, hit/block counts and the authored whiff meter result. The saved verifier passes.

The same 20 controls fail against the sealed uncorrected C61 binary. Those failures remain in `build/agent-painwheel/scythe-baseline61`; they were not filtered from the candidate suite. The original four high-meter grounded controls also match fully on the final candidate in `scythe-ground-final61`.

## Default suite and surrounding regressions

The default test keeps its 118 spacing and all damage, capture, release, recovery, rendering and projectile-travel assertions. Its source-189 positive now supplies the same legal rising-low inputs listed above, instead of directly starting a catch against a grounded target. A separate legal grounded QCF-HK check requires no damage, capture, hit or block in both facings. The complete corrected default suite passes.

| Final private check | Result |
| --- | --- |
| Legal Scythe panel | 20 matching outcomes / 11,240 ticks; zero restored or order differences |
| Existing legal grounded negatives | 4 matches / 2,248 ticks; zero restored differences |
| Hatred Guard panel | 56 positive matches / 16,800 ticks; zero restored or order differences |
| Earlier release and charged block | 16 matches / 4,800 ticks; zero restored or order differences |
| Frozen broad Painwheel survey | All 1,080 gameplay traces agree over 173,144 ticks; zero restored differences |
| Full default C++ suite | Pass |

The broad survey retains its existing classifications: 968 confirmed matches, 104 equal original misses and eight unsupported missing-positive-control annotations. It still exits 2 for those annotations; no positive coverage is awarded to them.

The private runtime matches `build/roster-source61.json` except for the reviewed hunks in `src/main_menu.cpp`. Its trace binary SHA-256 is `78c5cd92bfc7c6309c4852da911b59dfd5c97f2484e015691c6cb87a45d71b0e`; its full default binary is `c3f2cfb8d08cc1ae7291fa580772ca4762d90cb06361f8e83b299caa47bf0fbe`. `build/agent-painwheel/scythe61-pins.json` and `scythe61-evidence.json` bind source, link inputs, scripts, references, reports and full-default receipt. Old prepared misses, capture stops, failed panels and the unsuccessful seeded-air pilot remain preserved and receive no positive credit.

## Reproduction

```powershell
python -B scripts/painwheel_scythe.py --build build/agent-painwheel/scythe61 --out build/agent-painwheel/scythe-panel2-61
python -B scripts/painwheel_scythe.py --build build/agent-painwheel/scythe61 --out build/agent-painwheel/scythe-panel2-61 --verify-only
python -B scripts/painwheel_armor.py --build build/agent-painwheel/scythe61 --out build/agent-painwheel/armor-scythe-final61 --verify-only
python -B scripts/painwheel_armor_release.py --build build/agent-painwheel/scythe61 --baseline build/roster-c61 --previous build/roster-c58b --out build/agent-painwheel/release-scythe-final61 --verify-only
python -B scripts/roster_native.py --fast --jobs 1 --character painwheel --cases build/agent-coverage/p10/all.jsonl --build build/agent-painwheel/scythe61 --out build/agent-painwheel/survey-scythe-final61
build/agent-painwheel/scythe61/painwheel-moves-test.exe runtime/data02
```

The exact runtime patch is `build/agent-painwheel/painwheel-scythe-contact61.patch`, SHA-256 `265ae15ec2e6e7f38d3a969a342e115c3444e6de3e8dd5e374a4a5ea96fdb169`. The test patch is `painwheel-scythe-default61.patch`, SHA-256 `6aa91dfc13b7a9f3b1dd7bc69a618d432efead8273280b3228b5b4d20c6b9e5a`. Both passed `git apply --check` against the frozen shared tree. Further Flight, Install, live team and presentation work uses separate artifacts.
