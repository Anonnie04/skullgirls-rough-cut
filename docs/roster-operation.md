# Valentine's Operation in the W40 comparison

The [earlier point-capture probe](roster-special-capture.md) established
that child 24 takes control of the victim. The W40 adapter executes that
transfer on the emitting record, follows the independent toss, then lets
the original contact routine return the victim to Valentine.

The 24 measured inputs cover both player assignments, both facings and
Valentine or Filia as the opponent. They use 500, 300 or 299 meter. All
1,440 rows before the original tick 60 stop are identical. The extension
adds 6,168 rows for 7,608 total. All 24 inputs enter Operation, including
the eight 299-meter controls whose intended rejection remains unreached.

| Tick | Original observation |
| ---: | --- |
| 60 | The first native grab enters 239, `Operation_Toss`, and registers one hit. |
| 66 | Child 24 takes the victim on its first record. The point's holding value clears. |
| 95 | The point enters 240, `Operation_TeleportGrab`, while the helper is still carrying the victim. |
| 119 | Native recapture enters 241. The point has two hits and 25 ticks of stop. |
| 120 | The carrier scans Release on its own clock while the point has 24 ticks of stop. |
| 144–145 | The last stop is consumed and 242 begins on the following tick. |
| 214, 226 | The point enters 243 at the apogee and 244 on the descent. |
| 280 | The hidden landing sprite is 1. The third hit reduces victim life to 14,500. |
| 316 | The point still holds the victim in move 245, record 1, with six ticks left. |

## Evidence and bounds

In `valentine.vs-filia.p1.s-operation.super.r`, the spawner is at
X 2091.000244140625 and the victim at 2091.500244140625 before the
transfer. Slot 3A enables the birth call at 0049A62B, before the point
has committed its movement. The earlier probe ran this step after the
point update. Its tick 66 coordinates therefore differ from this trace.
At 0049B7CB the child consumes flag 0x200 in slot 8F, changing 1540 to
1028. The native routine clears the point's +338, puts the victim in
the child's +338, and changes the victim's +334 to the child. The
rescan at 0049824A publishes slot 9 from those pointers. The victim
moves to X 1941.500244140625 on tick 66.

At tick 119 the victim has no hurt boxes. The holder's sprite 1323 has
nine. The original 0049E5EC chooses the holder's geometry because slot
8F still contains mask 0x400. At 004A0F05 the original receives the
victim as the target and releases the child link. The queue check traces
0058C103, 0058976C, 005897D7, 00498AE0 and 00498E88 for the released
child. Its stop remains zero while the point's stop is 25.

`scripts/roster_operation.py` is limited to this handoff and the
measured time window. The original survey ends before child 53 and
the final release. The holding column records the point's own link
only. A cleared value during the toss does not indicate a free victim.

Run the checks from the repository root with the offline exporter.

```powershell
python -B tests/roster_operation_test.py --dump build/roster-w38/skullgirls-foit-dump.exe -v
python -B tests/roster_operation_queue_test.py --dump build/roster-w38/skullgirls-foit-dump.exe -v
```

## Separate W41 release and recovery checks

The longer fixture keeps the original 317 input ticks of each of the
eight 500-meter super trials and appends 1,183 neutral ticks. The W40
cases, their grades and their cache remain unchanged. The longer
fixture adds no rows to the survey. It measures point behavior through
the cinematic, release and return to standing. It does not compare
rendered frames, audio or camera presentation.

Child 53 appears at tick 325 and sets bit 5 on the point. The point
enters 246 at tick 335. Child 57 later signals its spawner, which must
finish the remaining clock on its 300-tick hold. The original code at
00498E88 calls the record routine once, then 00498EAC compares the
number of rescans against 500. The ordinary fixture's 64-pass bound
cannot cover this sequence. The separate adapter reads the comparison
operand from the pinned image. The test drives the original outer loop
with the current actor at each record and checks a separate saturation
control. At tick 532, child 53 requires 192 calls including the
terminating record. Each of the nine actors from children 54–56
requires 220.

| Tick | Original observation in all eight arrangements |
| ---: | --- |
| 537 | Child 53 sets bit 19 on Valentine. |
| 538 | The point consumes the flag and applies 4,000 damage. The fourth hit leaves 10,500 life. |
| 570–571 | Child 53 clears bit 5. The next point scan enters move 247. |
| 648 | The link clears. Filia enters 277 or Valentine enters 336 at Y 169.5 with upward velocity 17.5. |
| 679 | The attacker returns to Stand. |
| 763–764 | Filia stands at 763. Valentine stands at 764 in the mirror. |

The following commands export the eight validated original traces and
compare every tick to a particular host build and its rollback replay.
The second command needs a build with the longer Operation recovery fix.

```powershell
python -B tests/roster_operation_cinematic_test.py --dump build/roster-w38/skullgirls-foit-dump.exe --out build/operation-originals -v
python -B tests/roster_operation_recovery_test.py --reports build/roster-full40 --build build/roster-w41 --originals build/operation-originals
```

The aggregate SHA-256 over sorted pairs of case ID and canonical trace
hash is `2a44e2c270a32826d681f6055461f177a929d1826700904bf1811f313c4eaf0a`.
The first 317 ticks of all eight reproduce the corresponding W40
originals. Without `--originals` the recovery script checks the host's
timing and rollback behavior alone.
