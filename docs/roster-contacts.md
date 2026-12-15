# Conditional point contacts

The W21 survey on trace executable `49669b5e` stopped at a conditional
descriptor or possible child request in 720 input streams. Each input
used a mirror or Filia. Of these, 594 were unsupported at that point and
126 had already differed. The new [adapter](../scripts/roster_contacts.py)
passes the original hit conditions to the installed x86 code. A later
unsupported callback still ends the measured prefix.

| Fighter | W21 streams | Moves with the active descriptor |
| --- | ---: | --- |
| Annie | 48 | 192 |
| Beowulf | 40 | 128 |
| Big Band | 184 | 127, 160–162, 170, 173, 174, 176, 194 |
| Black Dahlia | 32 | 205, 250 |
| Cerebella | 40 | 178, 229 |
| Double | 8 | 146 |
| Painwheel | 40 | 189, 226 |
| Robo-Fortune | 96 | 111, 115, 124 |
| Squigly | 104 | 125, 132, 233, 286 |
| Umbrella | 40 | 143, 226 |
| Valentine | 88 | 220, 224, 238, 250 |

## Measurement

Configure the adapter once on a fresh emulator before any contact.
Unicorn may reuse translated blocks if a hook is added after an earlier
strike. The worker checks that its entry hook ran. Install it alongside
the other roster extensions in the comparison runner. The adapter's
`affects` function uses the previous explicit stop and fighter's move
list. It never derives an outcome from the host. Include the adapter
file in the cache fingerprint.

The ordinary fixture still supplies both actors, the original box
transforms, scalar descriptor fields and two incoming-script pointers.
The hook at `0049E470` verifies the installed pointer at actor offset
`0x378` and installs the authored child number at descriptor offset
`0x0a` before the first instruction. Offsets `0x24` and `0x28` point to
separate lists of 36-byte comparison nodes. The original code calls
`004918F0` on the recipient at `0049EE78` for the hit test and, when
needed, at `004A1205` for the post-contact child. The native return
controls each branch, including blocked hits, misses and captures.

The scene loop at `0058D43C` clears the active point's reserve number.
The next two roster entries receive theirs at `0058D469` and
`0058D49B`. On point contacts with a child, the adapter executes the
active assignment before testing the descriptor. The receive-side
slots `0x1a` and `0x1b` must then read 0 and 1. Leaving the old
placeholder 1 in both slots would wrongly suppress a child guarded by
the comparison between those slots.

## Original-only checks

From the configured project root, run the [contact tests](../tests/roster_contacts_test.py).

```powershell
python -B tests/roster_contacts_test.py --dump build/filia-parity/skullgirls-foit-dump.exe -v
```

All 14 tests passed with the W22 adapters. Two additional Eliza tests
bring the suite to 16 with the W24 contact adapter. These observations
use zero-based ticks and gap 95 except where indicated.

* Beowulf c.MK connected on tick 18 and left 15,075 life. The native
  condition returned 1. An isolated control setting recipient slot
  `0x90` to 1 returned 0 on ticks 18 and 19 and caused no damage.
* Big Band's medium Take the A Train reached move 194 at gap 780.
  The original rejected both air-grab attempts on ticks 57 and 58.
* Robo-Fortune c.HP requested child 72 on tick 24 and left 14,600 life.
  With down-back held, the native block kept life at 15,500 and took
  the exit before the child predicate. Big Band c.HP also reached the
  block exit. His unguarded hit requested child 27 on tick 24.
* Squigly c.HP requested child 89 on tick 22. Moving the opponent to
  gap 1300 left both this attack and Big Band's c.HP without a request.
* Umbrella s.HK entered the capture path on tick 36. The unsupported
  owner transition stops the ordinary point replay before that tick.

## Descriptors exposed after the initial extension

After the initial extension, the [entity adapter](../scripts/roster_entities.py)
advanced earlier spawns and exposed five more contact sites. These are
separate from the 720 initial stops. The six inputs below use
right-facing P1 mirrors at gap 780. The first scan column gives the
zero-based tick of the new descriptor. Checked ticks exclude the tick
of a later unsupported callback.

| Fighter and input | Move | First scan | Checked ticks | Original outcome |
| --- | ---: | ---: | ---: | --- |
| Annie North Knuckle M | 207 | 26 | 162 | No hit |
| Annie North Knuckle H | 207 | 32 | 42 | Requested child 35 |
| Beowulf Heavenly Buster | 238 | 68 | 317 | No hit |
| Eliza Sekhmet super | 243 | 94 | 104 | Entered the capture path |
| Marie Twirl H | 158 | 28 | 162 | No hit |
| Umbrella Hungern Rush | 210 | 53 | 196 | No hit |

Annie 207 inherits the hit from 206. Its child request checks the
recipient's point and reserve numbers, slot `0x90` and a tag. Marie uses
the same condition structure for child 44 with a different tag.
Beowulf 238 inherits 237's air-grab check for vertical speed at least
1 and a zero timer in `0x82`. Eliza tests whether the recipient is
the active fighter. Umbrella 210 inherits 209's descriptor, with
variants for active point and airborne checks.

In isolated replays with the extra move IDs enabled, all observations
preceding those stops agreed with the initial extension. Annie,
Umbrella and Eliza were also checked against Filia. Annie H requested
child 35 on tick 43 against Filia. The later child and capture were
outside this baseline. The [spawn extension](roster-spawn-contacts.md)
now follows Annie's child 35. A miss does not verify a successful contact.

## Big Band sound stun

In W21's initial extension, 64 streams reached the callback for child
27 or 29 and stopped. W22 routes the original request through the
paired [entity manager](../scripts/roster_entities.py). Without that
manager the ordinary contact replay still stops at the request.

The authoring data for 27, 28 and 29 each has one `SoundStunFX_Start`
move and 19 records. Each can emit 27 recursively. The manager checks
the entire dependency graph for attacks, geometry and unmodeled
commands. The contact guard further restricts all writes to the child
itself. The only nonlocal operands read the spawning particle's count
and mode from slots 168 and 175. The descendant initializer subtracts
one from the count. The manager's 48-body limit still applies. Child
63 fails the audit. Number 28 is present in j.Cymbals M/H descriptors
but the two measured births below only cover 27 and 29.

At `004A1211` the worker records the child and integer world hit
coordinates. It waits for the outer native call to return before
entering the entity manager, avoiding recursive Unicorn execution.
The absolute placement branch at `0049A3D4` sets the displacement.
The call at `0049A62B` enters the marker loop at `00498E88` before
the first ordinary movement update. The manager enters each new
descendant on the same tick. A fresh worker observes calls to the
original generator at `0048BE70`, starting with seed 1.

| Probe | Tick | Child | World hit X, Y | Bodies | Draws | Final RNG word |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| c.HP, P1 mirror right, gap 95 | 24 | 27 | 1680, 299 | 26 | 52 | 2207819405 |
| FootPedal L, P2 vs Filia, P1 left, gap 780 | 24 | 29 | 2182, 169 | 18 | 36 | 3397090333 |

Blocking c.HP and moving outside its range both left the creation
list empty. A test introducing a spawner write in the last record of
27 also rejected the graph rooted at 29. The measurements concern
the point actors and shared RNG. Child rendering and trajectories
have no separate comparison here.

W22 (`7c081458`) completed all 64 formerly stopped inputs. The 48
FootPedal cases matched for 9,936 ticks with no rollback differences.
All 16 c.HP hits differed on the receiver's Y coordinate, eight on
tick 24 from close range and eight on tick 46 from a cancel.

The c.HP hit remains an open timing question. On tick 24 in
`bigband.vs-bigband.p1.c-hp.close.r` and
`bigband.vs-filia.p2.c-hp.close.l`, the receiver has world Y 64,
support 1 and a pending vertical displacement of 40 in slot `0xCB`.
The paired reference reports floor-relative Y 0 while the W21 host
reports 40. Calling `0049C7B0` directly consumes that displacement
and clears support. This experiment reproduced the host coordinates,
but it did not establish when the scene makes the call. The late
attachment pass at `0058E75D` excludes the observed mode 0 in slot
`0x39`. Both streams remain differences pending confirmation of the
original update order.

## Eliza aerial Sekhmet summons

The 16 remaining W22 descriptor stops used gap 780. The medium and
heavy commands each ran in both player assignments and facings against
Eliza and Filia. For right-facing P1, hold up on ticks 4–7, then send
masks 4, 5 and 33 (medium) or 4, 5 and 65 (heavy) on ticks 12–14.
All other inputs are neutral through tick 169. The focused tests are
`FollowupContacts.test_eliza_aerial_summon_misses` and
`FollowupContacts.test_eliza_aerial_summon_overlap_stops_before_reaction`.

Both hit definitions in move 231 and the single definition in 238
have flags 27 and request child 65. Each uses the same three
post-contact tests on the recipient. Slot `0x1b` must be nonzero,
slot 7 must be zero and life in `0x40` must be positive. A successful
hit needs the last-contact relationship. The incoming scripts read and
write operand `[0x81, 0x40]`. Child 65 has 12 blood states, spawns
children 0, 4 and 65, and writes owner slots including `0x43` and
`0x8b`. A successful contact remains unsupported.

For these two moves the adapter requires the exact descriptor and
strict separation of every transformed attack and hurt rectangle.
Empty geometry alone never confirms a miss. At the original branch
`0049EBC9`, the worker stops on the overlap path at `0049EBD2` before
the incoming script runs. It accepts only the miss exit at `0049EBCD`
with AL zero and no contact result. In both gap-530 controls the
independent box check refused overlap. Hiding the precheck rectangles
in the tests still led the original to its overlap path and stopped
before any reaction. At gap 780, all 40 scans reached the miss exit
without evaluating the post-contact guard.

| Strength | Descriptor | Native scans | First differing tick | Original and W24 host |
| --- | --- | --- | ---: | --- |
| Medium | 231, j.Sek_Axe_End | 54–56 | 33 | Life 15,094 vs 15,494 |
| Heavy | 238, j.Sek_Cartouche_ForReal | 37–38 | 31 | Life 15,138 vs 15,498 and Y 310.583344 vs 210.583344 |

The follow-up with adapter `6c59f7c7` and host `643de77a` reproduced
the first differences in all 16 inputs. All 728 previously measured
ticks agreed field for field with the cached original prefixes. The
new reference reached 2,720 ticks. None of these 16 comparisons passed.

In the right-facing P1 mirrors, the native dispatcher debited owner
life through `[9, 0x40]` before the first collision scan. Move 229
subtracted 400 on tick 33, and move 238 subtracted 360 on tick 31.
The ordinary drain accounted for another 2 on each tick. On heavy,
record 0 of move 238 had slot `0xb0` set to 1 and added 100 from
`0xa8` to world Y in `0xa1`, from 274.583344 to 374.583344. The
reported Y subtracts the floor height of 64. The last-contact pointer
was null and neither replay dispatched a script using operand flag
`0x81`. The earlier differences are independent of the unmeasured
blood collection branch.

## Boundaries

At `004A1211` a successful request needs a scene allocation. The
baseline adapter stops there for unmodeled children, including Big Band 63,
Squigly's flame manager and Annie's burst chain. The extended replay
includes Squigly's and Annie's effects.
Random draws can change later gameplay even when the child has no hit.
The point-only exception covers Robo-Fortune 72 and Valentine 69 after
checking each `OnlyState` controller for empty geometry, no attacks,
spawns, random draws or external writes, and only permitted local
operations. It omits the controller's presentation and lifetime. A
failed audit remains unsupported. The tests also compare ordinary
strikes before and after configuration using separate emulator workers.
