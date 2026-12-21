# Painwheel Super Spin Dash displacement

The [original motion adapter](../scripts/roster_roll_motion.py) covers the
first grounded hit in move 239. The descriptor from 238 has zero base
stop. Its incoming script sets stop to 20 and requests a horizontal move
towards the attacker through slot `CA`.

With P1 facing right at gap 780, input masks 4, 5 and 49 on ticks 4–6
produce a hit on tick 125. The defender has 13,500 life. At
`0058E750` the late attachment pass leaves a detached point at X 2280
with the requested step −150. On tick 126 the first frozen scan changes
the stop counter from 20 to 19. The live point pass at `0058C828` calls
`0049C7B0` and consumes the request. X becomes 2130 and slot `CA`
returns to zero. The point stays at that X on tick 127.

| Attacker | P1 facing | Impact X | First frozen X |
| --- | --- | ---: | ---: |
| P1 | Right | 2280 | 2130 |
| P1 | Left | 1470 | 1620 |
| P2 | Right | 1500 | 1650 |
| P2 | Left | 2250 | 2100 |

The [native test](../tests/roster_roll_motion_test.py) reads the live
actor at both call sites for mirrors and Filia. The adapter rejects
vertical displacement, airborne contact, attachment or an unconfirmed
step. The W38 pilot replayed 16 Super Spin Dash inputs from reset. In
every case the first changed original sample was tick 126. All preceding
samples matched the signed body-gap reference.

The 24 Crawl inputs used the signed body-gap reference unchanged.
Move 223, record 4, latches the first contact on tick 96 and sets
`A8` to 50. Record 5 immediately decrements it to 49. At tick 106
the loop resets slot 3 from 6 to zero before the new descriptor connects.
On tick 145 the duration reaches zero and move 224 starts on tick 146
after 26 hits. The local host and restored replay matched all 12,680
ticks for the combined 40 inputs. The eight below-meter Crawl inputs
retain the earlier intent note.

```powershell
python -B tests/roster_roll_motion_test.py --dump build/roster-w38/skullgirls-foit-dump.exe -v
```
