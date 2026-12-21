# Ms. Fortune's persistent head in the W39 comparison

The W38 paired fixture started Ms. Fortune in Stand with the setup latch
already set. It omitted the actor emitted by `CreateHead`. The W39 adapter
in `scripts/roster_head_setup.py` restores that actor for attempts declared
against moves 157–166 or 209–213. This covers 56 survey inputs. The
independent Head Spike route, which can strike the owner's own head, is
outside this scope.

## Original execution

Move 20 has one conditional emitter. With bit 10 clear, the original
predicate enables child 0 at (0, 0). Its script sets slot 39 to 1 and
the variant sets the latch, preventing another birth. The test checks
that predicate separately. In the comparison fixture the latch is
already set. Before the first input, the adapter restores the emitted
head on each Ms. Fortune side. This produces two heads in a mirror
and one against Filia.

The existing actor manager uses 0049A320 for the spawn offset and
0049A5CE for suppression. The adapter runs 0049A412 to populate the
spawner, owner and opponent pointers once both points exist. The head
uses its owner's input history. Its initial 3A is zero, so the ordinary
child clock controls startup. The actor remains active through point
recovery. The explosion emitted by move 213, child 43, uses the usual
native contact check. No hit occurred at this spacing. These probes do
not establish the result of a closer explosion or reconstruct a full
match intro.

In `msfortune.vs-filia.p1.s-headbowlorrecall.special.r`, tick 36 requests
20 units of movement. `Roll_Bowled` reads the owner's pre-commit A0 of
1460 and adds 60. The host had used the committed X of 1480, placing the
head 20 units too far forward. At tick 54, the original head center is
2110.5. Its rightmost attack edge is 2168 and the nearest low hurt edge is
2178. At tick 55 the original head center is 2144.5 and the hit reduces
Filia's life to 14,750 with nine ticks of stop.

In Headsplosion, records held in moves 210 and 211 continue to execute.
The test runs the original record caller from 0049B0AB through 0049B244,
including 0049B181. Slot AB alternates on all 19 repeats in move 210
and three in move 211. The head enters move 59 at tick 58 and reaches
−225 in slot AE at tick 80. Its owner enters 212 at 81, then 213 at 145.
The ground transition after 431 goes through 424 and reaches 52 on tick
206. This accounts for the earlier 19-tick discrepancy in the
[historical probe](roster-headsplosion.md).

## Isolated checks against W38

All inputs use both player assignments and both facings. The table gives
the first changed tick in the new original traces.

| Input | Cases | Mirror | Filia |
| --- | ---: | ---: | ---: |
| Head Bowl and between-down attempts | 16 | 53 | 55 |
| Same commands after the release setup | 16 | 144 | 145 |
| Headsplosion at 300 and 500 meter | 16 | 81 | 81 |
| Headsplosion rejection at 299 meter | 8 | 53 | 55 |

All 4,904 earlier point rows were unchanged. The 9,328 changed rows
account for the remainder of the 14,232 observations. The isolated host
pilot agreed on all 56 complete traces and all rollback comparisons.
The 16 supers and eight rejection controls satisfied their original
intent. The other 32 inputs entered 164 instead of the requested 160 and
remain unreached. The original survey and W38 banks were preserved.

The original-only test hashes every complete trace and its W38 prefix.
It also checks both original contact timing and the zero-hit super exit.
Run it from the repository root with the offline exporter.

```powershell
python -B tests/roster_head_setup_test.py --dump build/roster-w38/skullgirls-foit-dump.exe -v
```
