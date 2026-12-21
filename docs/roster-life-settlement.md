# Ms. Fortune s.MP life settlement

The W37 paired original omitted the fractional life writeback between the incoming hit expressions and the next immediate record. A separate original replay of the affected standing hits agrees with the existing host over all 40 selected inputs and 6,120 ticks, including rollback. The frozen W37 observations remain unchanged.

## Record timing

In `msfortune.vs-filia.p1.s-mp.close.r` the standing reaction `s.Hit` consumes the incoming descriptor on zero-based record 1. The first contact at tick 16 leaves current life 15,396.5 and recoverable life 15,431. The original calls `006F3820` for both slots and stores 15,396 and 15,431 before `004984B0` commits pending motion. Slot `0x3A` is still 1, so the updated values are available on the next immediate pass. The recorded integer at tick 16 is the same either way. Hit two exposes the discrepancy.

| Sequence | First changed tick | W37 life | Settled life | W37 final | Settled final |
| --- | ---: | ---: | ---: | ---: | ---: |
| s.MP | 20 | 15,293 | 15,292 | 14,824 | 14,822 |
| s.LP → s.MP | 33 | 15,068 | 15,067 | 14,658 | 14,656 |

The [original adapter](../scripts/roster_life_settlement.py) uses the supplied executable at `0049B5D4` through `0049B650`. It runs inside a point contact by Ms. Fortune move 112, once the recipient's `s.Hit` record has consumed its descriptor. This range includes both life writes and the ordinary motion call. The receiver's previous engine binding is restored on return or failure. Projectiles, guards, captured actors and other attacks have no new settlement path.

## Independent verification

The timing probe starts earlier at `0049B38A` with the actual pair's original scratch state. It follows the mode checks and observes `0049B579`, `0049B5D4`, `0049B61A` and `004984B0` in order. Its direct, instruction-counted x86 runs supply the digest in the [regression test](../tests/roster_life_settlement_test.py). The test repeats the broader path for the Filia example and checks every recorded field from the shorter adapter against the independent digest. It requires the supplied game, decoder and comparison dependencies and does not launch the host simulator.

```powershell
python -B tests/roster_life_settlement_test.py --dump build/roster-w37/skullgirls-foit-dump.exe -v
```

The selection includes any declared or observed s.MP. Each family spans both player slots, initial facings and opponents (mirror and Filia). Relative to the saved W37 original traces, 16 changed only in the defender's life. Every earlier tick was identical. The eight whiff, eight block and eight observed Rekka release controls remained identical for their complete durations. The W37 host hash begins with `617a5a52`. These are scoped original replay results and do not change the recorded W37 grades.

Painwheel's c.LP → c.MP and j.LP → j.MP first differ on the fourth hit. Direct probes show integral current life and a prior scaling value of 0.875 producing 183 and 218 damage. Those cases remain outside this adapter.
