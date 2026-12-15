# Original hit-triggered effects

The W24 reference stopped at a flame request or a nested heavy item
in 144 streams across Parasoul, Peacock, Annie and Squigly. Each
fighter faced a mirror or Filia. The follow-up used both player
assignments, both facings and the W24 trace binary `643de77a`.

## Initial follow-up against W24

| Fighter | Streams | Original ticks before | Original ticks after | Matched | Matched ticks | Different |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Parasoul | 88 | 13,652 | 20,140 | 80 | 17,908 | 8 |
| Peacock | 8 | 3,296 | 5,048 | 0 | 0 | 8 |
| Annie | 16 | 1,362 | 3,312 | 0 | 0 | 16 |
| Squigly | 32 | 904 | 4,480 | 24 | 3,224 | 8 |
| Total | 144 | 19,214 | 32,980 | 104 | 21,132 | 40 |

These are subsets of the roster survey. All previously recorded
original prefixes agreed field for field. All 144 replays reached
the input end, with zero host rollback differences. The first 136
probes used the flame adapter. The other eight used the subsequent
weight extension. The revised projectile hook also retained the earlier
disjoint tear path. Two medium-shot controls, P1 mirror right and P2
against Filia with P1 left, each preserved the entire 196-tick original
trace without creating a flame or advancing the RNG.

## Native branch and lifetime

The [contact adapter](../scripts/roster_contacts.py) installs both
predicate lists on the native descriptor. The installed x86 evaluator
uses `0049EE78` before striking and `004A1205` before requesting the
child. A request at `004A1211` captures the two signed integer hit
coordinates and the recipient's state. The adapter waits for the
outer x86 call to return before starting an effect. A request without
a strike result remains unsupported.

The [spawn adapter](../scripts/roster_spawn_contacts.py) supports
these bounded paths.

| Origin | Controller | Burst |
| --- | ---: | ---: |
| Parasoul tear 32 or 34 and Egret bullet 49 or 50 | 66 | 67 |
| Annie point move 207 and children 15 or 22 | 35 | 36 |
| Squigly point moves 125 or 132 and child 76 | 89 | 90 |

The three controllers share the reserve and point checks, the
recipient's `0x90` check and a fighter-specific tag check. Bullets
49 and 50 additionally require their own installed strike predicates.
The guard rejects an unknown list. A successful request enters the
original absolute placement branch at `0049A3D4`. Each new controller
and its immediately emitted burst read the saved last-contact state
through offset `0x2e0`. Later updates use the live recipient.

The graph audit checks both tables, including variants, tick scripts
and transitions. The controlled bodies have no attacks, active boxes
or external writes. The observer omits only the manager's palette
channel fetches into unread local color slots 99–101. The original
command tests, record clock, local assignments, appearance variants
and random draws still run. A separate 48-slot pool per side uses
the point's existing decks and shared RNG. A retired burst slot can
be reused for another burst of that same type after a full update.
Controllers and live bodies retain their slots. The audit rejects
any descendant of a burst. These tests measure point consequences,
spawn arguments and random consumption. They do not certify rendering,
palette colors or complete particle trajectories.

## Independent checks

Run the [original-only tests](../tests/roster_spawn_contacts_test.py)
from the configured project root.

```powershell
python -B tests/roster_spawn_contacts_test.py -v
```

Ticks start at zero. The RNG hook at `0048BE70` is installed before
the first replay to avoid cached translations. The checks include
the following native observations.

* Parasoul's light shot at gap 780 created 66 on tick 87 at world
  (2184, 287). The opponent had 15,125 life. A light airborne toss
  held for 23 ticks at gap 400 by P2 against Filia created 66 on
  tick 170 at (2163, 271), leaving 15,100 life. The controllers
  produced 12 and eight bursts respectively.
* Squigly's c.HP at gap 95 created 89 at (1607, 114) on tick 22.
  The recipient had 15,200 life at that point. The burst count and
  RNG call count were both 25.
* Annie's North Knuckle H created 35 on tick 42. The 21 bursts
  shared the scene stream with the earlier emitters. The full
  162-tick replay used 123 draws and only one initial seed.
* The heavy Peacock item emitted eight balls from child 33, move
  55, record 4. The original spawn iterator at `0049ADBA` precedes
  the script at `0049AE9A`, which flips the sign and increments the
  delay for the next ball. The P1 mirror drew once on tick 378 and
  eight times on tick 412. Initial X positions were 2054, 1892,
  2146, 1729, 2053, 1791, 2067 and 1844. The balls run their own
  clocks, scripts and collision scans.

Two controls use the additional paired spawn scene and are excluded
from the 144-stream table. Annie's standing Sagan Beam emitted 23
child-22 actors, one controller and 50 bursts over 317 ticks. The
first flame request occurred on tick 70. Parasoul's Crimson Hunting
emitted 46 child-49 and 23 child-50 bullets, with the first flame
request at (2175, 281) on tick 62. The controllers made 50 and 43
bursts respectively. Both controls use a P1 mirror at gap 780.

## Multiple active attackers

The original scene sorts actors by creation ID at `0058DDA7`. The
comparator at `0058A150` reads offset `0x2f0`. The earlier scan at
`0058DE27` excludes point recipients. In the normal contact scan,
`0058E210` chooses a recipient and `0058E260` walks the attacking
actors. A success from `005899F0` at `0058E295` branches to
`0058E2BB` and ends that recipient's source scan. The scene records
the served recipient at `0058E2FA`. The second pass checks that
list at `0058E36A` and also exits its inner loop on success at
`0058E3C1`. The recipient can be considered again on the next tick.

The [multiple contact tests](../tests/roster_multi_contact_test.py)
cover P1 mirrors and P2 against Filia at gap 780. They check that
no tick records more than one accepted attack on the same recipient.
They also exercise both outcomes of the native test and branch
instructions after the two calls. An independent counted emulator
reproduced all published fields and accepted contacts through tick 75
of each P1 input from the accelerated worker.

```powershell
python -B tests/roster_multi_contact_test.py -v
```

* The earlier Crimson Hunting mirror fixture accepted 69 hits,
  including two on tick 71 and four on tick 119. With the measured
  exit order the P1 mirror accepted 60 hits in 317 ticks. The fourth
  left 15,035 life on tick 71 and the fifth left 14,944 on tick 72.
  The P2 probe against Filia accepted 58 hits. W24's P1 host first
  differed on tick 62, before the two overlapping hits.
* Sagan Beam still connected 23 times in each assignment. On tick 70
  the native hit set stop to 12 and left 15,250 life. The next hit
  was accepted on tick 73 while the recipient still had 9 stop ticks.
  It left 15,000 life and refreshed stop to 12.
* An isolated P1 control temporarily changed recipient slot `0x3d`
  from 4 to `0x20` only during the tick-73 beam attempt. The original
  checks this bit at `0049ECE1` and reads projectile slot `0x90`,
  which was 1. It rejected the contact and preserved 15,250 life.
  Restoring the mask allowed the next contact on tick 74. This
  distinguishes projectile protection from a positive hitstop timer.

The firing order checks cover these two streams and the native
branches. They do not establish every projectile interaction or a
complete scene scheduler.

## Open differences

* Parasoul's rapid light toss differed on tick 187 in the P1 mirror.
  The host had three hits and the paired fixture had one. Three
  settled tears occupied nearby positions before ignition. The
  projectile fixture does not independently resolve tear-on-tear
  ignition, so these eight rows do not establish a host fault.
* Peacock's heavy-item discrepancy already existed on tick 385,
  before the nested balls appeared. Receiver vertical velocity was
  23 in the original and −23 in the host in the P1 mirror.
* Annie's North Knuckle H first differed in the receiver's height.
  The P1 mirror reference reported 0 and the host 120 on tick 42.
  Timing of the incoming displacement remains unverified, as in the
  [Big Band c.HP investigation](roster-contacts.md#big-band-sound-stun).
* Squigly's eight c.HP block-intent cases first diverged later in the
  receiver's movement. In the P1 mirror the native first strike
  actually hit. The reference reached move 33 on tick 94 while the
  host remained in 461. The input does not establish successful guard.
