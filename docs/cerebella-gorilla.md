# Legal GorillaThrow capture and recovery

The earlier supplemental GorillaThrow inputs began at a 95-unit gap and missed
in the original. Those eight original action misses remain unchanged. This
milestone supplies an independent positive spacing control for the same legal
quarter-circle-back plus LP+LK command.

## Original evidence

The first input-only sweep against Filia succeeded at gaps 250, 300, 350 and
400. Gaps 95 through 200 and gap 500 missed in that assignment. The mirror can
be caught at gap 500, so that distance was rejected as a universal far control.
The maintained comparison instead uses gaps 95, 300 and 900 against mirrors
and Filia, in both slots and facings. No move, capture, opponent posture or
resource is forced after initialization.

All 24 streams start at zero meter and run for 400 ticks. Both actors receive
new movement commands on ticks 300–309, after natural recovery. The eight
300-gap originals agree on the following timing:

| Event | Zero-based tick | Original observation |
| --- | ---: | --- |
| Attempt | 6 | `s.GorillaThrow` 166 |
| Capture | 16 | `Gorilla_Pull` 167, one hit, no damage |
| Spin | 49 | `Gorilla_Loop` 168 |
| Finish | 99 | `Gorilla_End` 169 |
| Release and damage | 125 | Two hits total, victim life 15,500 → 13,200 |
| Quiet recovery | 299 | Both actors in Stand, with neither holding the other |
| New controls | 300–309 | Both actors accept movement |
| Final recovery | 399 | Both actors in Stand |

The owner gains 2.5 meter when the attempt starts, another 3 on capture and
another 7 at release. The victim gains 1 on capture and 2 on release. These
balances are measured independently from the original records. The observer
uses the existing original stage-cap sampling rule and records both teams
through the complete timeline.

The new 95-gap measurements preserve every earlier observed field through all
2,136 ticks of the eight older prefixes. Their original `unreached` grades and
reasons remain attached to the older input IDs. A new explicitly requested
whiff control does not reclassify those earlier attempted captures.

## Runtime correction

On immutable W57, all 16 new close/far controls match. Every positive control
differs at capture tick 16. For example, P1 Cerebella against Filia has original
`hits = 1`, while W57 has `hits = 0`; original active and eligible are zero,
while W57 retains one. The original victim uses Throw_Stun move 336, while the
legacy host observer has no authored victim clock. The same edge should expose
owner/victim meter 5.5/1; W57 instead exposes 2.5/0.

`begin_standard_throw` includes Cerebella's super command grab but omits
`s.GorillaThrow → Gorilla_Pull`. Successful contacts therefore fall back to the
legacy capture controller. The proposed correction routes that exact pair
through the existing authored capture evaluator, using the installed pull,
spin, finish, victim attachment, hit-count and meter expressions.

The patch is saved at
`build/agent-cerebella/gorilla-authored-routing.patch`; SHA-256
`f13f776f3d5aa9ac2369d64e3c268cc8f8676d37f59952eaccb5248f4c0f4622`.
Shared runtime sources were left unchanged by this character worker. The patch
requires an integrated comparison before this milestone can be marked passed.

### C59 continuation

The C59 trace `7f45b7b2` includes the authored-capture routing change. It matches
all eight captures through release tick 125, including positions, hit counts,
life and both meters. At tick 126, the original victim has 25 stop ticks while
C59 has zero. The remaining fields still agree on that first differing tick.
The failed report and original bank remain at
`build/agent-cerebella/gorilla-c59/report.json`.

A read-only native memory-write trace identifies the request precisely:
original `0048C22B` writes the victim's slot `34` to 25 during
Throw_Stun_Exit, copying its authored slot `AE`. On ticks 127 and 128,
`00499A9E` decrements that stop to 24 and 23. The host reaction evaluator
already computes the new slot value but publishes fresh stop requests only
for its wall-flight boundary. The pending follow-up patch publishes a new
positive `34` after any ordinary authored reaction advance, before the next
frozen scan. It uses the script value, with no fixed pause count or fighter
exception. Native write context is retained in
`build/agent-cerebella/gorilla-stop-write-context.json`.

The focused C++ fixture also had an independent P2 input error: its loop's
`right` describes the tested actor, while `p1right` describes the stage setup.
The corrected input mirror uses the actor's facing. An independent comparison
confirms that all 24 corrected absolute setups and 9,600 input pairs equal the
native Python matrix. Both the C++ mode and native validator now explicitly
check the victim's 25-to-zero stop curve on ticks 126–151. These test corrections
do not change any original observation.

### C60 integrated result

C60 integrates the authored capture route and the generic positive reaction
pause publication. All 24 complete timelines match across 9,600 ticks, with
no restoration differences. The independent validator requires eight legal
captures, 16 range controls, the victim's full pause curve, both fighters'
recovery and all 2,136 unchanged earlier miss-prefix ticks. Its saved-result
verifier and the 24-case C++ `--gorilla` test also pass. Evidence is retained
in `build/agent-cerebella/gorilla-c60`; the trace is `a13a718b` and the C++
observer is `bcd15574`. The old failed W57 and C59 reports remain unchanged.

## Reproduction

Use a fresh output directory for each immutable host snapshot:

```powershell
python -B scripts/cerebella_gorilla.py --build build/roster-w57 --out build/agent-cerebella/gorilla-w57-r2 --cache build/agent-cerebella/gorilla-reference --cached
python -B scripts/cerebella_gorilla.py --build build/roster-w57 --out build/agent-cerebella/gorilla-w57-r2 --cache build/agent-cerebella/gorilla-reference --cached --verify-only
python -B tests/cerebella_gorilla_test.py --reports build/agent-cerebella/gorilla-w57-r2 --build build/roster-w57 --cache build/agent-cerebella/gorilla-reference --out build/agent-cerebella/gorilla-w57-r2/evidence.json
build/roster-current-release/cerebella-moves-test.exe runtime/data02 --gorilla
```

The W57 comparison and saved replay verifier correctly return failure for its
eight positive differences. The evidence validator passes without
`--require-match`, confirming the measured failure and preserved old prefixes.
Add `--require-match` when checking a rebuilt host; it requires all 24 complete
timelines to agree. The C++ mode covers the same spacing/opponent/slot/facing
matrix and restores states during capture, spin, release, recovery and later
movement.

The complete first-pass and combat banks remain separate. Armor and reflection,
live IPS/burst, extended team interaction and presentation acceptance still
need their own evidence.
