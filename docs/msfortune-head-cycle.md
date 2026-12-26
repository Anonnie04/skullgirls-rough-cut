# Ms. Fortune's legal Cat Call cycle

The current panel follows actual Head Bowl inputs into a second QCB+LP.
It holds that punch for either two or 150 ticks. The short input cancels Cat
Call and remains headless; the long input recalls and reattaches the head.
Neither branch seeds a move, head state, command latch or resource.

There are 32 complete controls: recall at input tick 182 or 262, short/held
inputs, mirror/Filia opponents, both player assignments and both facings.
They contain 16,576 ticks. The point scene runs the original paired actors,
head births and child clocks. The gap is 1,300; these are whiff controls with
constant 15500 life and 500 meter. Close contacts and live teams require
additional evidence.

## The measured cancellation defect

On the tick 203 marker in `HeadRecall_Loop` 161, original record 3 changes
slot A8 from -1 to 0 and requests an immediate scan through slot 3A. The
same tick then selects the authored cancel 162 and its record 0. Holding LP
is a positive control: the same timer/marker writes occur, but the original
stays in 161 until the head reattaches and selects 163 at 248.

The C58b host entered 162 on 204 and Stand 21 on 214. The original enters
those states on 203 and 213. The owner requires a marker rescan of the
existing ordered attach/cancel links. That scan must also retain the
outgoing loop's script, which the original dispatches before the marker.
It sets bit 21 before the point changes to 162. Omitting that script makes
the head stop early and leaves a persistent X offset.

The head needs its own existing immediate-link rescan. On tick 234 the
original changes from 24 to Wait 16, executes its record 0 marker, then
changes to Turn 18 and displays pose 1065 on the same tick. The head host
had waited until 235. Enabling `rescan_immediate_links` for the persistent
head reuses the common child evaluator and all authored predicates.

The independent phase probe is `scripts/msfortune_head_marker.py`.
`build/agent-msfortune/head-marker-original.json` records both released
and held native controls, including every select/record call in 161.
Its SHA256 is
`f26b879e8d6b988b43261c2a7db509d6ff1a3482c2c599370be5951adbec96fc`.

The independent owner/head phase witness is
`build/agent-msfortune/head-phase-native-v3.json`, SHA256
`13824353684d9f9235cb2bb4c1740ae04887e77c30188bd9de001015ae287676`.
`scripts/msfortune_head_phase.py` records every original select, record and
script dispatch from 200 through 240, including the actual flag words at
actor+2C4. Its two complete released/held controls retain all 16 earlier
native witness fields over all 956 ticks. The original banks are unchanged.

## Preserved raw comparison

The original bank is
`build/agent-msfortune/head-cycle-original/91ba98a55fc84b529a15bb62db454cc2fe881abf3580f616357d290cb1f97fc9`.
The input digest is
`8d1682e3d09497af52eed0efc5db3941f2193705746373819a24f75b9588df94`.
The native executable is
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`;
the frozen exporter is
`f56f9c76e99bc5588793ccb2d3a1c4239a3e8589ee75f270210a83d2460d266d`.
Each cache entry and all fixture dependencies are hashed in the reports.

The failed host is immutable
`build/roster-c58b/msfortune-moves-test.exe`, SHA256
`c74e8e68f15f1844651f1307bfe5080819101def91fdb32824e70adff8250f22`.
`build/agent-msfortune/head-cycle-c58b/full-audit.json` preserves 696 raw
mismatch ticks: 32 initial creation observations and 664 later observations
across the 16 short-cancel controls. The 16 held controls match every
field after the first tick. Neither branch has an intent failure. All 32
full-state rollback comparisons are exact; normal and restored outputs
both hash to
`88d300dc3a86952e67401c22571bd774caaa1d01ff1ebc39b4ff18106b7c62e0`.

The first marker-only patch was insufficient. C60's immutable observer
`99312dfd046afba761824b9bd14d3dbfc02dc361484731ac6914481e0f3009f7`
corrected the owner cancellation but produced 3,200 noninitial mismatch
ticks, including a 22-unit head X offset in the right-facing mirror.
The failed bank and exact ordinary/restored output remain at
`build/agent-msfortune/head-cycle-c60`.

The two-hunk correction is
`build/agent-msfortune/cat-call-complete-scan.patch`, SHA256
`63c19b86dc76d825b3fd03d6cfd4a190b2918d6a03ee41bcb5008c39b97cde39`.
It retains the original outgoing script and enables the common head
immediate rescan. The private snapshot in
`build/agent-msfortune/catcall60` changes only those two source regions
from source60 aggregate
`1c4a44b3e22b0dff0f019a65da173dbe5c009808b08f50826521c9381ff81f66`.
Its copied sources, libraries, objects and response files are bound by
`pins.json`, SHA256
`f3b1d6e3c563f89b5d3031555048fc26b006a48d958088f77eb77a215e1a4fa6`.

The private final observer is
`b7a3ab3d3f248dbf1fb0595976ef9dab8eced800f2967ac344156a27b069e641`.
All 32 cases agree on every field after tick zero: 16,544 observations,
zero noninitial differences and zero intent errors. Exactly 32 raw initial
mismatches remain. Every restore is exact; normal/restored outputs both
hash to
`f746e84f1a694b4752003c812b3be4fe9b9eedb46d976c91d866f81c62131e76`.
The complete results are under
`build/agent-msfortune/head-cycle-private-rescan`.

The same private source produced trace
`7470ffc8f4cadef4269c2d67c473a8b1953a9cb8912e82080e24669d625651d8`.
Its full frozen Fortune survey retains 976 matches and 80 equal original
misses through all 153,816 ticks, with zero rollback differences. All
1,056 native entries were cached from the unchanged `befa6807…` bank.
See `build/agent-msfortune/survey-private-rescan/msfortune/report.json`.
These are private-candidate results; common C61 validation is separate.

At tick 0, the native fixture's newborn head has pose 1/scale 1; the host has
already entered Attached with pose 1030/scale 0. Left-facing cases also
differ in facing at that point. These raw differences are retained.
They do not establish a visible defect or justify changing stage birth
semantics without the complete original creation phase. The full-field
audit reports every initial and subsequent difference separately; it does
not normalize them into a passing comparison.

The birth investigation remains open. `_Body` in `roster_spawn_scene.py`
initializes its reported pose to 1 and its private clock to record -1,
remaining 0, then defers a newborn with 3A zero. That is a fixture setup,
not a measurement of the complete original factory. The original factory
calls allocator 005A83F0 and initializer 00496C30. Disassembly shows that
initializer calling clock setup 0044DEB0, followed by its additional clock
adjustment at 00496F2A–00496F75. The factory copies the spawner's facing
at 0049A304 and tests the first-update gate at 0049A60D–0049A630.

An isolated cloned-actor pilot is preserved in
`build/agent-msfortune/birth-pilot.py`, its log and `birth-pilot.json`.
It executes the full original 00496C30 initializer, factory facing copy
and first-update gate, followed by two native ordinary record scans.
The probe source SHA256 is
`a2daee121910edae306c820172b5ab587a13afd178cbc087fe3008c8fe63be85`;
its result SHA256 is
`9e04eaceed9613f25d8e99668f618df664ac92b976794e210d3e162b76ee5c3b`.
The inputs are the unchanged left-facing P1 Fortune/Filia head cycle.
00496C30 receives ECX=the private cloned head and arguments
`(0, owner integer X, 64)` with the actual child-0 starting definition.
0049A304 receives ESI=that clone, EDI=the real owner and relative-spawn
flag 1 at EBP+18. 0049A60D reads the same clone through ESI. Actor lists,
definition and input storage are private fixture support, not a recorded
full allocator result. The native executable/exporter hashes are the
unchanged values recorded above.
After construction the clock is record 0/remaining 2/duration 2, scale is
1, facing is -1 and 3A is zero. The factory gate preserves those values.
The first ordinary scan executes record 0, changes scale to 0 and facing
to 1, and displays pose 1030. The second scan runs immediate record 1 and
ordinary record 2, leaving 500 ticks. The fixture's synthetic pre-record
clock therefore differs from the actual constructor clock.

This cloned-actor result does not establish the full allocator/stage birth
or its native draw pose before the first ordinary scan. The next proof
must preserve the actual allocator's actor/list/input context and compare
the first stage publication, then retain the earlier point/head timeline.
No birth runtime fix is proposed from the synthetic pose or default scale.

## Reproduction

Use the immutable C58b observer to reproduce the failed bank:

```powershell
python -B scripts/msfortune_head_cycle.py --build build/roster-w57 --host build/roster-c58b/msfortune-moves-test.exe --out build/agent-msfortune/head-cycle-c58b --cache build/agent-msfortune/head-cycle-original --cached --verify-only
python -B scripts/msfortune_head_audit.py --run build/agent-msfortune/head-cycle-c58b --host build/roster-c58b/msfortune-moves-test.exe --out build/agent-msfortune/head-cycle-c58b/full-audit.json --verify-only
python -B tests/msfortune_head_cycle_test.py -v
```

The first command intentionally returns 1 because the saved raw comparison
differs. `--verify-only` also checks that the report has not changed. The
full audit rechecks every referenced bank hash and normal/restored data.

The corrected private comparison and saved audit can be reproduced with:

```powershell
python -B scripts/msfortune_head_cycle.py --build build/roster-w57 --host build/agent-msfortune/catcall60/bin/msfortune-moves-test.exe --out build/agent-msfortune/head-cycle-private-rescan --cache build/agent-msfortune/head-cycle-original --cached --verify-only
python -B scripts/msfortune_head_audit.py --run build/agent-msfortune/head-cycle-private-rescan --host build/agent-msfortune/catcall60/bin/msfortune-moves-test.exe --out build/agent-msfortune/head-cycle-private-rescan/full-audit.json --verify-only
python -B scripts/roster_native.py --fast --jobs 1 --build build/agent-msfortune/catcall60/bin --character msfortune --out build/agent-msfortune/survey-private-rescan --resume
```

The first command still reports the retained raw birth differences. The
full audit must show zero noninitial differences; it continues to record
all initial differences without changing them.

The `msfortune-moves-test --head-cancel` mode runs 16 legal regression
controls: both player assignments/facings, short/held commands, and normal
execution or restore immediately before 203. It checks the native cancel,
Stand, visible head-turn ticks and the final attached/headless outcomes.

Full acceptance remains open. In particular, a legal tag/assist round trip
needs the original full head entity lifecycle, and close head contacts,
head capture interactions and presentation need their own comparisons.
The generic `team_native_handoff.py` helper preserves original actor
objects through real stage role/meter/pointer changes. Its owner-only
Dahlia pilot validates a round trip, but that proof does not establish
Fortune's head lifetime or deletion rules.
