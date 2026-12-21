# Supplemental Parasoul outcomes

## Integrated W37 replay

Trace `617a5a52` matched all **120 of 120** separate inputs over 21,440 frames. The original reached every requested outcome and registered 232 contacts. Restoring the simulation produced zero differences. The 60 missed survey outcomes are annotations. Their gameplay traces agree in full.

On takeoff the scripted defender can follow the immediate JumpRise guard link before displaying a rise pose. Filia can also start guarding on the tick Jump_Start launches her. On a crossover the back input changes sides immediately, while Filia retains the visual facing of her jump until she blocks. These changes recovered 16 takeoff cases and four crossing guards.

## Previous W33 result

Using trace `eaf05f11`, the same 120 original timelines produced 100 matches and 20 differences over 21,440 frames. All restored replays agreed. Sixteen guards diverged on takeoff at tick 13. The other four involved Filia's facing at tick 31 during the crossing j.B+LK. These cases remain separate from Parasoul's 1,360-case survey.

## Strict replay on W37

```powershell
python -B scripts/parasoul_outcomes.py --out build/agent-coverage/p10/parasoul-extra.jsonl
python -B scripts/compare-roster.py --jobs 1 --fast --build build/roster-w37 --cases build/agent-coverage/p10/parasoul-extra.jsonl --cache build/agent-coverage/p10/cache --out build/roster-p10-dev/extra37
python -B tests/parasoul_outcomes_test.py --baseline build/roster-full31/parasoul/inputs.jsonl --reports build/roster-p10-dev/extra37 --cache build/agent-coverage/p10/cache --survey build/roster-full37 --links build/roster-p10-dev/parasoul-links37.json
```

The strict test checks the original actions, controls and identities and requires every host comparison to pass. The optional `--survey` check verifies that the two reports use the same executable and original reference. The JSON output lists the separate control IDs for each missed survey action. To audit only the original evidence, omit `--survey` and `--links` and use `--originals-only`.

| Missed survey action | Cases | Evidence from independent controls |
| --- | ---: | --- |
| Air hit | 16 | A change in spacing or timing produced contact with both points airborne. |
| Air block | 24 | Guards against j.MK, j.D+MK and j.B+LK match through recovery. |
| Cancel | 8 | Both the initial attack and the heavy follow-up landed. |
| Crouch turn | 4 | The defender crossed over and the crouching point turned on tick 31. |
| Phalanx rejection at 99 | 8 | The original entered Phalanx at 99 and 100. It rejected the chord at 98. |

Each link keeps the opponent, player slot, direction and target move. The 52 non-meter links also preserve the requested action. The meter rows retain the failed expectation at 99 and identify all three boundary controls. No link replaces the original input or changes its grade.

## Isolated intermediate result on W32

The original x86 fixture reached all 120 requested outcomes. The intermediate W32 host matched 100 and differed on 20 airborne guard sequences. All 21,440 ticks were compared with zero rollback differences. The originals include 232 contacts counting both hits and blocks. Both fighters returned to idle in every stream.

These are new experiments. The frozen W31 survey retains all 19,544 inputs and their original grades, including the 54 Parasoul inputs with unmet intent. The W32 survey had 60 such Parasoul inputs, including six previously hidden by earlier host differences. No supplemental result counts toward either survey. The separate inventory check rejects duplicate IDs and duplicate physical input streams against W31 Parasoul.

[The generator](../scripts/parasoul_outcomes.py) emits 15 inputs for each combination of opponent (Parasoul or Filia), attacking player (P1 or P2) and initial P1 facing (right or left). IDs include `extra-`. All ticks below are zero-based.

| Trials | Inputs | Original evidence | W32 matched |
| --- | ---: | --- | ---: |
| j.MK | 24 | First hit or block at 26, gap 95 | 16 |
| j.D+MK | 24 | First hit or block at 19, gap 95 | 16 |
| j.B+WK | 24 | Crossover hit or block at 34, 42 and 50, gap 155 | 20 |
| j.MP → j.HP | 8 | Source hit 26, heavy enters 37, hits 51 | 8 |
| j.MK → j.HK | 8 | Source hit 26, heavy enters 37, hits 52, 59, 69 and 76 | 8 |
| Crouch turn | 8 | Move 21 changes to 25 and flips facing at 31, gap 155 | 8 |
| Phalanx | 24 | At tick 6, move 224 from 100 and 99 meter, fallback kick 115 from 98 | 24 |

For each single attack, the airborne defender jumps at tick 9 for j.MK and j.D+MK or at tick 26 for the crossover. A second trial changes the defender's guard. A third repeats the unguarded input with a 600-unit gap and must miss. The first contact requires both fighters above the floor. The j.HP cancel includes 180 ticks because the victim gets up at 156 in the mirror and 151 against Filia. Extending the pilot's 149 ticks preserved every earlier field in all eight streams.

Each 99 and 98 meter trial points to a successful 100 meter control with identical commands and spacing. The 99 and 100 traces agree on every recorded field including all six hits. The 98 trials never enter Phalanx. This measures the boundary for the recorded chord and leaves the prior 99 meter rejection request unmet.

## W32 guard differences

- **16 on takeoff.** For example, `parasoul.vs-parasoul.p1.extra-j-mk-block.contact.r` holds up on ticks 9–12 and starts guarding at 13. In both j.MK and j.D+MK, the original mirror enters move 402, pose 948 immediately. W32 shows 69, pose 156. Against Filia the original enters 369, pose 882 with one tick left. W32 shows 59, pose 130 with three ticks left. The height and upward velocity match. Both host defenders enter pre-block at 14, one tick late.
- **Four crossover guards against Filia.** In `parasoul.vs-filia.p1.extra-j-b-wk-block.contact.r`, both implementations enter air pre-block at 31. Filia still faces left on the original through 33 and turns at the block on 34. The host turns at 31. The mirror agrees through this crossover.

The timing above describes the earlier W32 build. For Filia, [the practice loop](../src/main_menu.cpp) evaluates `wants_guard` before `PracticeFighter::tick` sets takeoff velocity. `advance_guard_pose` also writes the current facing during air pre-block. For Parasoul, move 59 leads through 63 to 69. The first immediate record in 69 can link to 402. Inspect `CerebellaPlayback::animate_movement` in [cerebella.hpp](../src/cerebella.hpp) and the immediate link scan in [foit_effects.hpp](../src/foit_effects.hpp).

## Reproduction

The W32 evidence lives under `build/agent-coverage/p10`. Use a new output directory for another build. The generator and [offline check](../tests/parasoul_outcomes_test.py) run from the project root.

```powershell
$dir = "build/agent-coverage/p10"
python -B scripts/parasoul_outcomes.py --out "$dir/parasoul-extra.jsonl"
python -B scripts/compare-roster.py --jobs 1 --fast --build build/roster-w32 --cases "$dir/parasoul-extra.jsonl" --cache "$dir/cache" --out "$dir/validation"
python -B tests/parasoul_outcomes_test.py --baseline build/roster-full31/parasoul/inputs.jsonl --reports "$dir/validation" --cache "$dir/cache" --originals-only
```

The comparator exits 1 on the measured W32 differences. The final command validates the original controls, impact timing, life and recovery independently and reports host grades. Omit `--originals-only` to also require all 120 host comparisons to pass. The saved report is `build/agent-coverage/p10/validation/parasoul/report.json` beside its exact `inputs.jsonl`. The earlier pilot in `verification` used the shorter j.HP duration.

| Artifact | SHA-256 or bank key |
| --- | --- |
| `build/roster-w32/filia-trace.exe` | `1d395bd03698678db93091454f47da77cb7409981be90615d56bb46750cba5f3` |
| `build/agent-coverage/p10/parasoul-extra.jsonl` | `525b04d37949ad2c82e7cb2c10f7e17411bb7bf8740a5d6d5296e53640e2646d` |
| Isolated bank under `build/agent-coverage/p10/cache` | `373f6fea32d3ee0113923011dc6b62eaaff0d18d9428d48da3a22e277753d88c` |
