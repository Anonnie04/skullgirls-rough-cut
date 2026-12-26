# Cerebella command branch comparison

`scripts/cerebella_transition_audit.py` adds 19 separate input families. Each
family covers Cerebella mirrors and Filia, both player slots and both physical
directions. The 152 streams contain 40,448 ticks. They remain separate from
the existing 1,144-stream combat survey and 72 first-pass point inputs.

The additional inputs cover strict and lenient dashes, three launcher jump
directions, reverse and airborne kara throws, release from the aerial heavy
punch glide, and five follow-ups from each of run startup and the run loop.
The original x86 selector records the selected source and destination before
immediate transitions execute. Seeing the eventual Kanchou or jump animation
alone supplies no credit for an earlier dispatch branch. An identical original
action miss keeps its note instead of becoming a confirmed command.

## Findings

The first W53 diagnostic found 24 gameplay differences. Sixteen begin on the
first airborne input tick; the other eight begin during uncaught Showtime.
Ordinary and restored host replays agreed with one another. The pending
corrections use the installed authored records:

* On tick 8, after four neutral ticks and four held Up ticks, original
  `00498ae0` selects `51 → 55 → 61 → 96 → 113` when LP is pressed. The original
  displays j.LP pose 326 immediately. W53 instead displays Jump_N 62, losing
  the fresh attack. HP at that same boundary enters move 126 and changes
  vertical motion on the original tick. The movement adapter now enables
  immediate Jump_Start rescans specifically for Cerebella and admits the
  installed Normals dispatcher's destination range during that handoff.
  The normal movement range is restored on every other call. Other fighters
  keep their independently measured selection rules.
* In the run-loop Showtime controls, original move 209 reaches record 10 and
  adds twelve facing-relative units to X on every held record tick. W53
  applies the first addition, then skips the next addition on tick 95 because
  move 209 has a possible grab successor. No victim has been captured. The
  adapter now continues the uncaught 209 records through the same held-record
  evaluator already used for Cerebella's other live motion records. The
  captured-target gate remains in effect.

The original launcher traces select `111 → 45/46/47` on tick 31. The first
diagnostic incorrectly named source 110 despite pressing c.HP. The maintained
fixture uses source 111. This correction changes the requested source metadata;
it does not change an original observation to match the host.

The initial W53 diagnostic is retained at
`build/agent-cerebella/transition-w53/report.json`. It has 80 confirmed rows,
48 identical annotated misses and 24 differences. Of those 48 annotations,
24 were the launcher source mistake described above. The remaining startup
Run Stop, punch Kanchou and Showtime attempts did not select their requested
startup branch. Successful loop controls remain separate. Source patches are
pending comparison on a rebuilt integrated executable; the W53 report is not
a successful post-fix result.

The corrected-input W54 diagnostic on trace `8fa2f795` reproduced all 24
differences, with 104 confirmed branches and 24 identical startup misses over
the same 40,448 ticks. Its saved-observation verifier reproduced the report
exactly. This snapshot preceded both source corrections. A private rebuilt
playback probe subsequently passed LP and HP on takeoff in both facings,
including original poses and vertical speeds, and the two signed Showtime
offset checks. That probe is a focused implementation check; the complete
152-input comparison subsequently passed on meter-publication pilot
`88fe3737`: all 40,448 ticks agree, with 128 confirmed source/destination
branches and 24 identical startup misses. The saved-observation validator also
passed and found no restoration differences. This run used the existing
original bank with `--cached`; no original observation was regenerated.
See `build/agent-cerebella/transition-meter56/report.json` and
`build/agent-cerebella-transition-verify56.log`.

The final common W57 trace `887b0298` retains the same 152 complete
comparisons and 40,448 ticks: 128 confirmed branches and 24 identical startup
misses. Its saved-observation verifier also passes against the unchanged
original bank. See `build/agent-cerebella/transition-w57/report.json` and
`build/roster-cerebella57.log`. The common `cerebella-takeoff` CTest passes.

## Reproduction and evidence checks

Use the immutable build snapshot being checked, with its recorded original
exporter. Replace the output directory for each build:

```powershell
python -B scripts/cerebella_transition_audit.py --build build/roster-w54 --out build/agent-cerebella/transition-w54 --cache build/agent-cerebella/reference
python -B scripts/cerebella_transition_audit.py --build build/roster-w54 --out build/agent-cerebella/transition-w54 --cache build/agent-cerebella/reference --verify-only
python -B tests/cerebella_transition_audit_test.py
build/roster-current-release/cerebella-moves-test.exe runtime/data02 --takeoff
```

The report binds the original dependency bank, exact input cohort and host
executable. Saved ordinary, restored and original observations are compared
again by `--verify-only`; a changed input, grade, observation or report fails
verification. The three offline regressions check the complete assignment
matrix, raw source/destination grading and preservation of frame differences
when the intended command was missed. The C++ command suite also exercises
first-tick airborne inputs for all six normals and the repeated uncaught Showtime displacement in
both facings.

This comparison does not finish live IPS-to-burst, full team guard switching,
automatic intro presentation, every armor or reflection interaction, or the
full ordered-link inventory. Keep those requirements open until measured.

The later [C61 default-suite audit](cerebella-default-suite.md) records the
public-start fixture correction, native lunge controls and original-backed
Deflector observation/RNG corrections. The default suite passes privately;
its finite remaining move, team and presentation queue stays open.
