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
