# Point throws and the release tick

The W31 comparison used Windows trace `b05a9b5a`. A one-tick discrepancy
on release and a repeated stop later in recovery had different causes.
The first affected the original replay. The second affected host playback.
All checks here use mirror matches or Filia, with zero-based ticks.

## How the original visits the victim

At `0058C0A1` the scene saves the owner's victim pointer before running
the owner's action. A negative pose selector unlinks the victim through
`00497850`. When the owner is P1, the victim still receives the ordinary
visit at `0058C103`. When the owner is P2, the scene uses the saved
pointer for the visit at `0058C1A8`. The callback at `00589530` reaches
`00499A9E` on the released body and subtracts one tick from slot `34`.
The ordinary stun scan at `00498ED1` follows. A positive stop keeps the
stun timer in slot `35` unchanged.

The earlier paired replay sampled input after unlinking and missed this
decrement. The [point release adapter](../scripts/roster_point_release.py)
uses the existing native freeze scan when a measured owner releases a
victim with positive stop. The active link, owner move and victim state
select the behavior. Suppressed or immediate transitions stop the probe
if their timing is unknown. The [Umbrella check](roster-actor-contacts.md)
has its own scope and remains separate.

The [native test](../tests/roster_point_release_test.py) captures both
actors immediately before the owner's turn and again just after unlinking.
It replays the scene loop from `0058C040`, substituting the measured owner
action while the original image chooses and executes the victim's visit.
It checks the call addresses, actor identity, number of decrements, stop
and stun. Run it with the local files from the
[original reference setup](roster-reference.md).

```powershell
python -B tests/roster_point_release_test.py -v
```

## Measurements

The independent scene probes covered 72 releases over 12,296 ticks.
All 5,896 ticks before the first changed samples agreed with W31.
The table groups both player slots and both directions. The timer pair
shows the value written by the throw and its value at the end of that
same tick.

| Throw | Owner move | Release tick | Victim stop | Cases |
| --- | ---: | ---: | ---: | ---: |
| Peacock forward and back | 150 | 105 | 9 to 8 | 16 |
| Painwheel forward | 150 | 61 | 9 to 8 | 8 |
| Painwheel back and reverse control | 150 | 59 | 9 to 8 | 16 |
| Painwheel air | 164 | 51 | 9 to 8 | 8 |
| Marie forward and back | 140 | 75 | 3 to 2 | 16 |
| Valentine air | 163 | 147 | 13 to 12 | 8 |

Valentine's victim has five stun ticks both before and after this visit.
The next throw record changes the stop again on tick 148. In the Peacock
cases the owner retains nine ticks on release while the victim has eight.

The adapter replay covered 304 inputs and 55,288 ticks. This selection
includes the four fighters' throw attempts, Painwheel reverse controls
and Peacock Goodfellas. The 72 affected timelines reproduced the
independent probes. The other 232 were identical to their W31 original
traces.

Against the corrected original, the unchanged W31 host matched 38 of the
72 inputs. Eight regular Painwheel back throws agreed frame by frame but
missed the requested move 147. The eight reverse controls passed. There
were 26 earlier discrepancies and no rollback differences.

* Marie's eight back throws first differ in horizontal position on tick
  28. Two forward throws differ in X on tick 64 or 73.
* Painwheel's eight air throws differ in victim height on tick 49.
* Valentine's eight air throws already differ while linked on tick 78.
  The original replay shows a victim stop of eight and the host shows zero.
  The release test proves the visit on tick 147. It does not settle the
  earlier attached interval.

## Host recovery after the link clears

The isolated Windows candidate `d6f3df46` tested two changes to the
host. Squigly move 145 record 19 assigns 12 ticks to both the owner and
the last contact. In the forward throw this happens on tick 49, after
release on tick 48. Both timers reach zero on tick 61. The old host
published the victim's assignment a second time on tick 62. Black
Dahlia's move 140 record 16 also writes the last contact's stop.
The candidate clears the pending contact and opponent assignments in
the throw playback once the point has received its copy for that update.

Double's air throw releases on tick 67. Its follow-up strike on tick 68
sets 25 stop ticks on both sides. On tick 69 the original owner has 24
and W31 still has 25. The candidate synchronizes the resolved hit and
pause with the still-active throw playback for that same descriptor.

| Candidate group | W31 matches | Candidate matches | Remaining differences | Checked ticks |
| --- | ---: | ---: | ---: | ---: |
| Squigly | 56 | 72 | 0 | 12,360 |
| Double | 64 | 72 | 0 | 12,360 |
| Black Dahlia | 48 | 56 | 16 | 12,360 |
| Total | 168 | 200 | 16 | 37,080 |

All 168 earlier matches stayed matched. The 32 repairs covered 5,472
ticks with no rollback discrepancies across the 216 inputs. Black
Dahlia still had eight ground throws differing at tick 14 and eight
air throws differing at tick 32. These candidate results are separate
from the release probe and from the [roster totals](../CHARACTER_PARITY.md).
