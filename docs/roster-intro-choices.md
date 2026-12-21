# Held entrance buttons

The selected-clip comparison starts directly inside an entrance.
This separate test starts at each fighter's IntroPose, applies one
held button to the loading input and follows the controller through
the first cue. The six buttons are LP, MP, HP, LK, MK and HK.
Both physical player slots and both facings are checked in a mirror
setup. The 408 inputs cover the 17 scripted fighters. Filia's own
held buttons are covered by the earlier Filia comparison.

The native probe uses the installed command links and original
controller at `0059C622–0059C761` to deliver the cue to the active
team slot. The initial invisible pose lasts six ticks. GetInput
appears on tick 6 and the button dispatch executes on tick 7.
The pre-round controller raises slot 87 from 1 to 2 on tick 10
for P1 or 40 for P2. These are zero-based times. Each reference
retains the intermediate command scans. For example, Squigly's
Swing goes through 624 into the 625 loop on the same tick.

| Fighter | LP / LK | MP / MK | HP / HK |
| --- | --- | --- | --- |
| Parasoul | Bow 564 | Chopper 566 | Soldiers 562 |
| Peacock | 542 | 544 | 540 |
| Umbrella | 607 | 605 | 603 |
| Marie | 546 | 544 / 548 | 550 |

The individual reports give every fighter's actual command index.
The host run uses the loading input, reset and normal Menu tick.
The second host run saves just before tick 6, advances six ticks
speculatively and restores before applying the same inputs.
The comparison includes move, record, remaining ticks, pose,
position, direction, horizontal scale, A8, A9 and the cue. It
checks the current command's marker history separately from the
per-tick host fields.

W53 went straight to a cycled entrance on all 408 inputs. Each
first difference was on tick zero. The six commands on every fighter
appeared in the independent native trace. The baseline report is
`build/agent-character/p14/release/w53-choices/report.json`.

The first local implementation followed each fighter's dispatcher
but still advanced too far on 12 routes. In these entrances, each
immediate rescan requested by slot 3A consumes one tick of a
multi-tick record. The distinction is visible in two cases.

- P1 Squigly HP or HK visits record 1 of move 625 six times
  on tick 7 and record 2 five times. The end-of-tick result is
  record 2 with one tick left and pose 1179.
- Beowulf LP or LK switches from 682 to 683 at the cue. On P1,
  tick 10 visits record 1 three times and ends with one tick left
  and pose 1060. P2 reaches record 3 with four ticks left and
  pose 1061 on tick 40.

After applying this clock rule to scripted held entrances, all
408 scratch comparisons matched across 10,608 samples, including
the restore checks. The two local results are in
`build/agent-character/p14/release/ci25-choices` and
`build/agent-character/p14/release/ci26-choices`.

```powershell
$e = "build/agent-character/p14/release"
python -B scripts/roster_intro_choices.py --build build/roster-w53 --out "$e/w53-choices"
python -B scripts/roster_intro_choice_report.py --build build/roster-w53 --reports "$e/w53-choices" --out "$e/w53-choice.json"
```

Both commands exit nonzero when differences are recorded. The
report command validates the native keys, cue boundaries and saved
normal and restored outputs before producing a separate
`--evidence` input for the first-pass inventory. A new
build can reuse the earlier measurements with
`--reference "$e/w53-choices"` and a different output directory.
The program checks all source digests and compares the original
input files. Use `--character parasoul` for a focused run or
`--fresh` without a reference for fresh original measurements.

The scope is one held button on the selected local point with
the default seed 1. Controller polling hardware, network loading,
two simultaneous human selections, combination buttons and the
rest of the chosen animation are outside this check. See the
[selected entrance comparison](roster-intros.md) for the later
body, prop and ending observations.

## Peacock group commands

A separate pilot checks the two group links from Peacock's
dispatcher 535. Holding any two or all three punches with no kicks,
or any two or all three kicks with no punches, reaches 546 on tick
7, then 547 at the cue. The original selected that route in all
32 controls across both slots and facings. W53 differed on all
32, over 832 samples in
`build/agent-character/p14/release/w53-car/report.json`. The first
single-button fix still skipped these links because their physical
button fields were unconstrained. Their conditions read the
synthesized Two Kick and Two Punch states in fields 8 and 9.
This group check is separate from the 408 single buttons.

