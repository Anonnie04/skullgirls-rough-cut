# Ordinary throw meter

The [capture comparison](../scripts/roster_capture_meter.py) starts both teams at zero meter on the forward, back and aerial throw controls already exercised by the point suite. A capped team can hide a missing gain. Each original input otherwise keeps its spacing, player assignment, opponent, facing, duration and both input histories. Both players and directions are present against the mirror and Filia. The actor under test must actually hold the other actor.

The W52 point reports identify 424 throw intentions. Of these, 408 fully exercised the requested move and release, covering 70,888 ticks across 17 fighters. The other 16 remain separate diagnostics.

- Painwheel's eight original back throws enter success move 148 instead of the requested 147. They have the same physical setup and masks as the independently identified reverse-throw successes.
- Eliza's eight short back throws still hold the victim at the last observed tick. Each is the first 169 ticks of its corresponding 275-tick completed throw. Release occurs at zero-based tick 169.

For each diagnostic the script verifies the earlier original traces agree throughout the common prefix and verifies the same physical inputs after the meter change. The diagnostic reads the corresponding section of the new original trace. The host still replays the short or alternate-intent case independently with and without snapshot restoration. A field difference, incomplete reference, absent hold or failed restore remains a failure. None of those 16 rows increases the completed move count. Any trial without an active holder in the earlier reference is listed separately. There were no such exclusions in the W52 set.

## Measurements

The [point reference](../scripts/roster_reference.py) reads the two actors' slot `42` after the paired update. The supplement records those balances beside all ordinary observed fields. It compares the host's exact meters at binary32 precision even on entry, attachment and release ticks. The compressed original files contain every observation. The JSON reports also record the ticks at which either balance changed and the full list of ticks with an active hold.

In Parasoul's ground throws both teams gain 5 on tick 11 and reach 15 on tick 69. The aerial throw grants 5 at tick 19 and another 8 at tick 70. Umbrella's two ground throws grant 1 on tick 11, 2 on tick 43 and 2 on tick 76. Her aerial throws attach on tick 19 but the first award is 4 at tick 35, followed by 2 at tick 72. [Dedicated regression checks](../tests/roster_capture_meter_test.py) exercise these timelines from fresh original runs.

The initial point capture occurs after the usual actor write pass. A grant through `11:42` in that first marker must reach the opponent in the same update. Parasoul's aerial entry also writes the owner's team through `19:42`. The held record must preserve the initial award so that the release adds to the correct balance. Equal grants in these examples are specific to their records. Peacock's aerial throw awards the owner roughly 1.42857146 per hit and the victim 2.

### Owner publication review

The original `0048BEC0` resolves `19` through the opponent and then that
opponent's point actor. `0048C150` writes slot `42` at the resolved actor's
`+108`. For an active point, `1:42` and `19:42` therefore address the same live
meter. For a reserve, `19:42` addresses its active teammate. Twelve independent
sequences through the original `0048C260` dispatcher confirmed the point alias
in both player assignments and both expression orders at three starting
balances. A separate reserve setup confirmed that `19:42` updates the active
point without changing either the reserve's local slot or the opposing meter.
See `build/agent-cerebella/meter-native-alias.json`.

The capture host must publish an authored team balance for every fighter.
Cerebella's ground successes 139/140 grant five on their first record and ten
later; aerial success 149 grants through the same destination. Valentine's
153/163 and Painwheel's 164/166 landing records also use `19:42`, independently
of their `11:42` victim grants. A prior character allowlist omitted these owner
awards. The zero-meter comparison exposes the omission instead of hiding it
at the five-bar cap.

An enabled team snapshot alone does not establish that a record wrote it.
The stale-value concern was checked against all 17 installed root tables:
their 102 assignments directly to `1:42` occur exclusively in PushBlock and
PushBlock_End tick overrides or variants, with none in capture records. There
are also no individual scripts combining `19:42` assignments with `1:42`
reads. The exact expressions and locations are retained in
`build/agent-cerebella/direct-meter-writes.json`. The publication change still
requires the complete zero-meter bank and separate command-grab comparisons
on its rebuilt executable; this inventory review does not substitute for
those replays.

The frozen supplemental command-grab replay on pilot `88fe3737` retained all
48 inputs, references and action grades: 32 confirmed commands and 16
identical misses over 19,128 ticks. The independent validator passed, including
4,840 earlier original-prefix ticks and the historical 344-row Fukua floor
control. It also checked release, follow-up hit timing and restored execution.
These historical references contain no meter fields, so that replay alone
does not establish exact command-grab meter awards. See
`build/roster-first56/commands` and
`build/agent-cerebella-commands-verify56.log`.

The separate [`roster_command_meter.py`](../scripts/roster_command_meter.py)
comparison adds exact team balances to those same 48 inputs in a new private
original bank. On `88fe3737` all 19,128 ticks and 38,256 settled team-meter
samples agree, with the same 32 confirmed commands and 16 original misses.
Every earlier observed field is checked for equality before the added meter
fields are accepted. Both restored execution and the saved-observation
verifier pass. See `build/agent-cerebella/command-meter56-stage/summary.json`
and `build/agent-cerebella-command-meter-verify56.log`.

The observation phase is explicit. Original stage update `00589530` caps the
actor after animation and before new contacts. The fixture executes its
actual `00589975..005899A6` block, which loads the installed 500 constant at
`008081A0`, in that pre-contact phase. After contacts, the observer executes
the same block on a private copy to report the settled balance exposed by the
host. It records the raw live-slot transitions separately. Post-contact raw
slot equality is not claimed, and the scratch observation never alters the
live actor. An earlier raw-only comparison is retained as a diagnostic,
separate from the passing stage-aware bank.

The [native cap tests](../tests/roster_command_meter_test.py) execute that
original block at six boundary balances and verify that private observation
leaves the live slot unchanged. The frozen-field test rejects truncated or
changed earlier observations. Reproduce the independent panel and verifier:

```powershell
python -B scripts/roster_command_meter.py --build build/roster-meter56 --out build/agent-cerebella/command-meter56-stage
python -B scripts/roster_command_meter.py --build build/roster-meter56 --out build/agent-cerebella/command-meter56-stage --verify-only
python -B tests/roster_command_meter_test.py --native
```

The final common W57 trace `887b0298` retains all 408 ordinary throw
comparisons, all 70,888 ticks and the 16 diagnostic controls. All four bank
tests pass with `--require-matched`. Its separate 48 command-grab meter
comparisons retain 19,128 ticks and 38,256 settled team-meter samples, with
32 confirmed commands and 16 identical misses. The saved verifier passes;
all supplemental originals were reused unchanged. See
`build/roster-first57/resources/captures`,
`build/agent-cerebella/command-meter57/summary.json`,
`build/roster-captures57.log` and `build/roster-command-meter57.log`.

## Native baseline

The prepared W54 reference bank contains 408 complete zero-meter throws. Both team balances were sampled over all 70,888 ticks, with 1,216 ticks on which one or both balances changed. Every earlier gameplay observation agreed with the W52 point archive at the same tick. The 16 diagnostic trials preserved their common prefixes and active holds.

The first measurement lacked the point suite's extended camera and release adapters. It stopped before Big Band's zero-selector release on eight air throws. The final measurement uses `roster_native`. It retained 312 unaffected trials after checking their adapter scopes and complete earlier observations, then measured all 96 Big Band, Eliza, Beowulf and Black Dahlia throws with the extensions installed. No stop was graded as a match. The reference results establish the original timings. Host comparison and restoration are separate checks.

## Reproduction

Use a completed point comparison and its archived original cache. By default the script reads the ordinary cache under `build/.roster-reference` and writes the independent capture cache under the selected output directory. Set `--originals` and `--cache` for other locations. Use `--native-only` for original measurements before a host rebuild and `--fresh` to request new measurements.

```powershell
python -B scripts/roster_capture_meter.py --build $build --points build/roster-full52 --out "$run/resources/captures"
python -B tests/roster_capture_meter_bank_test.py --reports "$run/resources/captures" --require-matched
python -B tests/roster_capture_meter_test.py --dump "$build/skullgirls-foit-dump.exe" --host "$build/filia-trace.exe"
```

The cache key covers the installed image, asset archive, exporter, x86 fixture and its per-fighter adapters, Python dependencies and capture code. Input keys cover both players. The report separately identifies the point manifest, source trace digest, fresh input and original output digests, and the observed host binary. The [bank tests](../tests/roster_capture_meter_bank_test.py) independently reopen each native file and check the meter transitions and holding intervals.

These counts cover the measured ordinary throws only. Command grabs, throw escapes, simultaneous incoming attacks, assists and meter caps need separate cases.
