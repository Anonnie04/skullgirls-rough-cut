# Parasoul tear ignition

The [earlier spawn survey](roster-spawn-contacts.md) found eight rapid light
toss differences. Its reference paired each projectile with the opposing
point only. A settled tear can also receive a hit from a friendly tear.
The [tear adapter](../scripts/roster_tear_chain.py) uses the original
contact routine for each live settled recipient in creation order.
This check covers mirrors and Filia in both player slots and directions.

## What changed on the original side

The source and recipient keep their own actors, local boxes, facing and
world coordinates. The original descriptor carries the child 66 request
and both predicate lists into `0049E470`. The settled tear has no point or
reserve slot and does not trigger that emitter. Its slot `0x8f` is
`0x1a`, so the earlier helper-only pass at `0058DE37` skips it.

On a hit the executable writes the source pointer at recipient offset
`0x2e0` and leaves byte `0x366` at `0x45`. The next update executes
`0049821F..0049824A` to publish the pending hit for the link scan.
The original tests inspect the source team and the hash of
`ParasoulTearSet` (2111428354) at source offset `0xbc`.
The ground link selects move 11 and immediately enters 12. In the air
the equivalent moves are 4 and 6. The adapter allows those links after a
measured hit, leaving the other external ignition paths unsupported.

The ordinary scene scan at `0058E210` visits each recipient separately.
The first successful source exits the inner loop at `0058E29C`.
`0058E36A` excludes that recipient from the second pass.
The same source can ignite two distinct tears, while two fresh tears
must hit the same opponent on separate ticks. A source that has yet to
hit the opponent retains its descriptor for the next scan.

## Native controls

Run the [original-only tests](../tests/roster_tear_chain_test.py) with the
configured local executable, data, native dependencies and FOIT dumper.

```powershell
python -B tests/roster_tear_chain_test.py -v
```

Ticks start at zero. With gap 400, P1 facing right against another
Parasoul, the light input is neutral for four ticks, then 4, 5, 129.
Press 128 every third tick from 9 through 96, leaving all other masks
neutral through tick 278. The tests also swap player slots and direction.

| Tick | Native event | Point hits | Recipient life | Stop |
| ---: | --- | ---: | ---: | ---: |
| 176 | Move 13 hits the point and both move 9 helpers | 1 | 15,100 | 7 |
| 177 | Both helpers enter move 11, then 12 | 1 | 15,100 | 6 |
| 187 | Both reach move 13, the first fresh attack hits | 2 | 14,500 | 8 |
| 188 | The remaining attack hits during stop | 3 | 13,900 | 8 |

The original ground contacts at tick 176 were (1797, 138) and
(1785, 138). Moving just the first recipient to X 1946, 1947 or 1948
put its hurt rectangle's left edge at 1871, 1872 or 1873 against the
source's right edge of 1872. The native test accepted the one-unit overlap
and the touching edge at (1871, 84) and (1872, 84). It rejected the
one-unit gap. The second recipient still ignited in each control.
With the medium button, the two air contacts occurred at (2020, 606) and
(1997, 606) on tick 186. Neither added another point hit.

## Cache and host checks

The comparison runner remeasured all 240 streams with a declared or
observed tear root (189, 193, 197, 201, 205, 209, 210, 211 or 212).
It checked those roots for cache reuse only. No scenario identifier or
host outcome selects the native behavior. Of the 53,064 original rows,
52,328 remained identical to the earlier spawn bank. All 232 unaffected
streams matched in full. The other eight first changed on tick 187 and
retained the same prefix through tick 186.

W24 host `643de77a` still differed in those eight streams. It reported
three hits and 13,900 life on tick 187. The updated development host
`7bbd9e04` matched the corrected reference in all 240 streams, with zero
rollback differences. The measurements cover these point and helper
interactions. They leave opposing projectile timelines and unrecognized
contact descriptors outside the verified scope.
