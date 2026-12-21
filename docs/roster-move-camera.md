# Viewport reads in ground throws and airborne moves

The [native viewport adapter](../scripts/roster_move_camera.py) runs
`00498423` through `00498456` in the original image. The actor is passed
in EDI. The camera has already been updated for the current tick. The
adapter reads the viewport on the original actor before a linked throw
scan, or before the selected flight record executes. This supplies slots
`0F` and `10` for the horizontal edges and `11` for the ceiling.

## Ground captures

Beowulf's `s.ThrowAttempt` 169 enters 170, then `GrabMode_Stand` 267.
That move and 317 read both viewport edges. Black Dahlia's attempt 138
enters `s.ThrowSuccess` 139 and then 140. Both read the horizontal
bounds. The adapter starts only on those two ground attempts and reads
the edges while the source holds a target. The existing air adapter
also selects some of these inputs for cache validation because they
contain a capture. Its runtime hook only services air attempts.

At gap 95, right-facing P1 uses masks 144 or 145 on tick 4. In mirrors,
Beowulf and his held target are at X 1461 and 1672 on tick 26.
Black Dahlia and her held target are at X 1534 and 1647 on tick 14.
The [original tests](../tests/roster_move_camera_test.py) also check
the bounds on each actor against the live viewport. An incidental
unsuccessful startup in RushGrab or Empower leaves the prior trace
eligible for reuse.

## Flight

An empty slot `11` incorrectly lowered flight height on the first
active update. Painwheel's 200, 201, 215 and 216 read the ceiling during
flight. For an upward jump on ticks 4–7 followed by 4, 5 and 129 on
ticks 12–14, the ceiling is 720 at tick 14 and 738 at tick 25.
The fighter's height on tick 14 is 183.5. The grounded command reaches
height 22 on tick 7. The below-meter Hatred Install input also enters
this flight path.

Big Band's `j.Timpani` 210 hands off to 211 and 212. Their authored
vertical correction uses the ceiling. In the P1 right-facing mirror,
jump on ticks 4–7 then send 4, 6 and 386 on ticks 12–14. Height stays
at 182.5 through loop entry on tick 88. In move 211 the four-tick
records decrement `A8` on held ticks. The end move 212 starts on tick
208 with damage 1200. The original command also accepts the tested
below-threshold attempt. Its earlier intent label remains a separate
diagnostic.

## W38 focused comparison

| Scope | Inputs | Ticks | First changed original tick |
| --- | ---: | ---: | --- |
| Beowulf forward and back throws | 48 | 8,112 | 26 in eight inputs |
| Black Dahlia forward and back throws | 48 | 8,112 | 14 in eight inputs |
| Painwheel ground and air flight | 24 | 5,192 | 7 or 14 |
| Big Band Timpani | 24 | 7,800 | 88 |

The 80 unchanged ground controls include misses, escapes and opposite
facings. The camera pilot used W38 host and restored replays for ground
throws and flight. Big Band's original camera correction first exposed
a separate move-clock difference on tick 208. A local build with the
meter and held-record corrections matched all 24 Timpani inputs.
Across these checks, all 29,216 observed ticks match. The probes cover
both assignments and facings against the same fighter and Filia.

```powershell
python -B tests/roster_move_camera_test.py --dump build/roster-w38/skullgirls-foit-dump.exe -v
```
