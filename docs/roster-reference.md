# Original roster replay

The [paired roster adapter](../scripts/roster_reference.py) uses the pinned
image and character archive checked by the [Filia fixture](filia-original-reference.md).
It executes selected original routines offline in Unicorn. Its only input
from project code is the static FOIT export, including boxes and attachment
points. The two implementations share that decoder, so these comparisons
cannot rule out a common decoding error.

[Spawned actors](roster-spawn-scene.md) use separate move tables and clocks
in the same offline scene. The [cohort audit](roster-spawn-results.md)
follows the formerly interrupted inputs, including those with a discrepancy
before the original stopped. The [full comparison](roster-spawn-extensions.md)
also covers earlier matches and dependent meter controls.

## Paired practice cases

Each case selects the fighter under test with `character` and places it in
slot 1 or 2 with `player`. `opponent` always names the other point. Only a
mirror or Filia is currently eligible. `facing_right` and optional `x`
describe the first slot. Meter and each pair of masks are in P1, P2 order.
Every trial resets the input history, the x86 actors and the random seed.
The stage is 3750 by 2000 with a 64-unit floor and 15,500 life per side.

Both points run the original command selector, script dispatcher, record
clock, movement, floor and camera code. The adapter indexes Stand and
Throw_Stun by name and keeps different fighters' geometry and named points
separate. A commanded throw may originate on either side. The observer
reports both points' moves, records, remaining ticks, poses, facing,
position, velocity, hit descriptor, damage, eligibility, hitstop, life,
hit and block counts, and capture state. The [runner](../scripts/compare-roster.py)
checks whether the intended outcome occurred and compares floats at single
precision. Each report records the fields used. Meter, combo accounting,
camera coordinates and hitbox rectangles need separate checks where the
paired report lacks a field.

The fixture starts at the playable idle. When the table uses
`CreatePersistentObjects` or `CreateHead` before Stand, the setup latch
comes from that entry. It does not replay all persistent companions.
Umbrella starts at the default hunger tier. Her separate probes below
measure passive changes and selected commands. Shared visual effects
and children with only local visual state are outside the point comparison.
For Parasoul and Peacock this includes effects writing parent flag 18, which no solo
root move reads. The paired comparison installs four additional adapters
in both its fast workers and its counted retries.

- [Non-striking children](roster-entities.md) run in private slots with
  separate pointers to the owner, opponent and immediate spawner.
- [Projectile contacts](roster-projectiles.md) bind selected Parasoul
  and Peacock summons to the two live points.
- [Conditional contacts](roster-contacts.md) let the original evaluate
  strike and on-hit predicates against the receiving actor.
- [Mirror trades](roster-simultaneous.md) require agreement under both
  native contact orders through the end of recovery.

Unmodeled child requests, character callbacks, simultaneous reactions
outside those mirror attacks, special captures and unsupported setups
still stop the reference. A checked prefix cannot certify the stream.

The optional `--fast` adapter maps the emulator's private scratch bytes
directly into the worker and caches the type of each x86 register. A
watchdog replaces per-instruction counting. A stalled call is interrupted
and fails the worker's replay. Original return-PC checks, fields and
comparison criteria remain in effect. Keep its dependency key distinct
from the counted adapter. Build products and measured traces stay local.

### Reading measured prefixes

The [first-difference index](../scripts/roster_open.py) groups differences
by action, opponent, zero-based tick and fields relative to the tested
fighter. Each example shows up to two changed fields using the named
case's physical slot labels. The underlying report retains both the first
difference and the later reason for stopping, when both occurred.

These four `build/roster-final` reports on observer `a08ec371` illustrate
how a child request can end a replay. Each row counts only streams that
stopped on a child request. The last two columns partition that count.

| Fighter | Child stops | Unsupported | Differed before the stop |
| --- | ---: | ---: | ---: |
| Parasoul | 360 | 360 | 0 |
| Peacock | 520 | 520 | 0 |
| Umbrella | 208 | 168 | 40 |
| Cerebella | 24 | 16 | 8 |

Parasoul's move 189 requested child 33 on tick 18 in 96 streams and
tick 108 in 24 others. Peacock's move 140 requested child 8 on tick 24
in 120 streams. The point traces end before they can establish linked
effects' timing, ownership, contacts or destruction. The separate
[projectile checks](parasoul-peacock-projectiles.md) cover selected
paths and have their own results.

Umbrella's move 189 requested child 74 on tick 76 in 16 streams.
The eight forward grabs agreed up to that point. All eight back grabs
already differed. In `umbrella.vs-filia.p1.back-grab.throw.r` on tick 43,
the original positions were 1479 and 1559.5. The build reported
1480.66663 and 1561.16663.

The [comparator](../scripts/compare-filia.py) requires exact integers
and equal finite single-precision floats, accepting either sign of zero.
The [meter regression](../tests/roster_meter_trace_test.py) checks that
`99.3888855` round-trips to `99.38888549804688` and that the adjacent
float `99.3888931274414` fails. In these four reports no first difference
consisted solely of one-step changes to positions or velocities. This
check says nothing about differences after the first or beyond a stop.

## Reproducible checks

From a configured project root with the metadata exporter available, run
the original-only tests. They do not start the installed game.

```powershell
python -B tests/filia_original.py --dump build/filia-parity/skullgirls-foit-dump.exe -v
python -B tests/roster_original.py --dump build/filia-parity/skullgirls-foit-dump.exe -v
python -B tests/roster_cerebella_reference_test.py --dump build/filia-parity/skullgirls-foit-dump.exe -v
python -B tests/roster_gregor_trade_test.py --dump build/filia-parity/skullgirls-foit-dump.exe -v
```

The roster tests check the seventh command step, queued tech boundaries,
incoming script selection during a launch, named points, meter thresholds,
random predicates, dynamic categories, visual-child exclusions, the matchup
gate and reverse-order replay across the two emulator adapters. These
observations of the pinned setup are independent of host simulation output.

### Character command details

For Parasoul's Phalanx with four idle ticks and masks 4, 6, 386 facing
right, a start at 99 meter reaches move 224 on tick 6. The initial
command fails. The selector then enters Normals and s.WK. Its immediate
record grants enough meter for the second command scan on that same
tick. At 98 the same script reaches 99.38888549804688 and stays in s.WK.
At 100 the selector enters 224 directly. Both successful cases debit
the meter to zero on tick 9.

The [meter trace](../scripts/roster_meter_trace.py) runs all 128
Parasoul and Peacock command-selection probes. It reads both native
slots `0x42` at the end of each tick and compares both practice
`exact_meter()` results at single precision. It also checks move entry,
matched threshold controls for rejections, normal point fields and a
restored replay. Any hit, block, capture or life change invalidates the
pre-contact setup. The separate [record audit](../scripts/roster_meter_audit.py)
exposes intermediate writes hidden by a same-tick command rescan.

```powershell
python -B scripts/roster_meter_trace.py --build build/parity-release
python -B tests/roster_meter_trace_test.py -v
```

Build `a08ec371` matched 128/128 probes over 1,280 ticks and 2,560
meter observations, with no restored-replay differences. The 64 entries
and 64 rejections use identical controls across both physical slots and
directions, with the other fighter's meter fixed at 500. Peacock's
Laser path rose from 99 to 101.5 on tick 6. Fat Man reached 101.5 on
tick 7. Both paths from 97 reached only 99.5. These ten-tick probes
end before later super costs or contacts. The report stores both meter
timelines and the first divergence, if any. They are supplemental
measurements on existing streams.

The [random predicate adapter](../scripts/roster_predicates.py) packs
Cerebella and Umbrella frame predicates containing operand 4. The original
command evaluator at `0046DC00` handles short-circuiting, and the original
random routine at `0048BE70` consumes each draw. The test compares 100
seeds on an Umbrella throw variant against direct calls, including the
resulting generator state.

Annie and Marie change move categories during play. The [category adapter](../scripts/roster_categories.py)
preallocates an empty vector for each point and move definition in the
original lookup tables. This supplies storage in the offline process,
which has no game heap. The original operations add and remove tags with
opcodes 118 and 119. Tests query `0069DC70` on both points before and after
the changes, then verify that a new trial starts with empty vectors and
that an ordinary pair still uses its original empty map.

### Camera-dependent scripts

The original point update at `00498423` reads the unmodified viewport
at scene offset `0x23c`. Script slots 15 and 16 receive left and right.
Slots 17 and 18 receive top and bottom. The isolated point selector
does not publish these values by default. A native floor step can
still enforce the movement limits even when those script slots are
uninitialized.

The [Rush Hour adapter](../scripts/roster_rushhour.py) republishes the
viewport for Double's move 185 record 18 and the tick variants on move
186. The exit disables the wall constraint in slot `0xa3`. On the
right-facing P1 mirror at gap 780, tick 72 reads left 1250 and exits
to x = 950. Mirrored, the right edge is 2500 and x reaches 2800.
The earlier fixture used zero edges and gave x = −300 or 300.
Forcing the wall constraint on in an isolated `0049C840` control
clips the same steps to 1234 and 2516. Those are fighter movement
limits and differ from the script inputs.

Other potential readers in the installed point moves include the
following. An entry in this list alone gives no evidence that the
corresponding action ran or that a missing edge caused its first
difference.

| Script input | Paths requiring independent checks |
| --- | --- |
| Left and right | Peacock Beatdown, Cerebella Gorilla Pull and Super Throw, Eliza's aerial wall slam, Beowulf grab modes, Black Dahlia throw scripts and Umbrella's special captures |
| Top | Painwheel flight, Big Band Timpani, Eliza's Bird Dive and the common ceiling-bounce reactions |
| Top and bottom | Robo-Fortune's detonation fall |

### Cerebella Showstopper

The [Cerebella diagnostic](../tests/roster_cerebella_reference_test.py)
uses a 1700 by 900 arena, floor 145 and a mirror at x = 450 and 550.
It starts player one directly in move 218. Player two holds right, the
back direction for that player. This reproduces the effect test's setup
and does not verify recognition of the circular command.

The frame reader at `0044E3B7` maps serialized flag `0x100000` to mask
`0x08` in byte `+0x1b`. The update at `0049AC76` tests that bit before
setting the owner's threat flag. The defender reads this as slot 8
at `00498350`. Every distinct startup and variant flag for move 218
leaves it clear. All five flag patterns on jab 98 set it.

The defender stays in WalkBack 29. Separation reaches 158.5 on tick 4.
On tick 45 the attacker at 428 and defender at 586.5 use sprites 786
and 70. The attack box spans x = 516 through 814 and y = 139 through
325. It overlaps 14 hurt rectangles and the native contact routine
captures. Move 223 reaches record 5 and requests child 7 on tick 275.
The probe ends at this request. It does not measure that effect's
lifetime or rendering.

### Returning to idle after an intro

The [intro regression](../tests/intro_moves_test.cpp) uses mirrors.
In the installed Cerebella and Parasoul tables, Stand 20 selects
TurnStanding 24 when slot `0x38` (facing) differs from `0x17` (direction
to the other fighter). The first turn record copies `0x17` to `0x38`.
With the test starts at 700 and 1000, P2 needs both slots set to −1.
The previous handoff set the C++ facing flag alone. The first Stand
record restored it from the default +1 in `0x38`, leaving a turn queued
when the next playable tick published −1 in `0x17`.

Initializing both slots before animating the first Stand record in
`finish_practice_intro()` let both mirrors pass. The next failure in
`build/roster-windows14.log` was Umbrella on P1. Her move 20,
`CreatePersistentObjects`, runs an immediate record and hands control
to Stand 21 in the same tick. Stand already tests the same pair of slots
for its link to TurnStanding 25. The defaults are +1 in `0x38` and zero
in `0x17`, so even the right-facing player needs the initial direction
published before this scan. The same initialization now covers Umbrella.

The test checks the idle move and freeze state after ordinary completion
and skips. It does not compare facing on the handoff tick against the
original. For example, `tick_peacock()` refreshes facing on its first
grounded Stand update. A matching idle move alone cannot verify which
direction the preceding frame showed.

The Windows test loop used for `roster-windows14.log` listed 17 fighters
including Filia. The revised loop also selects Robo-Fortune's Float Down
535, Teleport 539 and Bison 541.

### Cerebella's kick against Gregor

The [original contact test](../tests/roster_gregor_trade_test.py) replays
the two spacings in [super_trades](../tests/movement_moves_test.cpp).
The fighters start equally far from x = 1875. After six idle ticks Filia
enters quarter-circle back and two kicks. The chord is tick zero in the
Windows test. Cerebella presses LK on tick 113. On tick 122 (input index
130), Gregor 172 uses sprite 582 and Cerebella's standing LK 100 uses
sprite 202. There were no earlier hits or blocks.

| Starting gap | Gap on tick 122 | Gregor overlaps | LK overlaps | Filia life | Cerebella life |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 800 | 174 | 0 | 5 | 14,900 | 15,500 |
| 750 | 124 | 4 | 6 | 14,900 | 15,050 |

The overlap counts use world rectangles from `0049E350` and include
equal edges as at `0049E9ED`. At gap 750, one of the six LK contacts
touches only at x = 2106 with Filia on the left. With Filia on
the left at the wider spacing, Gregor reaches x = 2263 and the nearest
vertically aligned hurt box starts at 2304. Closing the gap by 50
changes that 41-unit miss to nine units of penetration. The two original
`0049E470` calls keep both outgoing attacks installed before the incoming
scripts run. Both slot assignments, facings and call orders agreed about
which hits connected. Filia received 20 ticks of stun and recoil of −11
when facing right. At 750 Cerebella also received 30 ticks of stun and
recoil of +24. Both signs reverse when mirrored.

All 16 original probes passed. Host observers `a08ec371` and `8803582d`
agreed on the first contact tick, hits, life and recoil in all eight setups. For
the trade, the isolated calls left both stop counters at 7 when LK ran
last and 4 when Gregor ran last. The host used 7. These probes leave
the original scene's call order, final stop and subsequent recovery
unverified.

### Beowulf movement handoff

The Beowulf survey on observer `5f69e1cd` had 296 first differences
where only the returning movement clock was one tick high. The cached
original bank `a030df77` gives the following recovery boundaries for
the right-facing P1 mirror. Records and ticks start at zero.

| Input | Last attack record | First movement record | Original ticks left | Earlier host ticks left |
| --- | --- | --- | ---: | ---: |
| s.LP whiff | 112 record 16 on tick 25 | 21 record 1 on tick 26 | 5 | 6 |
| c.LP whiff | 125 record 13 on tick 25 | 22 record 1 on tick 26 | 6 | 7 |
| j.LP whiff | 149 record 12 on tick 36 | 99 record 1 on tick 37 | 3 | 4 |
| Chair recall input | 126 record 12 on tick 28 | 24 record 1 on tick 29 | 1 | 2 |

The movement player should own the first visible successor record. A
display-only correction would leave later pose changes late. For s.LP
the original reaches Stand record 2 on tick 32. The chair recall input
fell back to c.LK, so that row gives evidence only for the transition
into Uncrouching. A separate landing case kept JumpFall_Loop on tick 48
and reached move 43 on tick 49. The earlier host showed an unentered
move 42 on tick 48.

### Same-tick recovery scans

In the W13 survey (`a08ec371`), 460 first differences across 12 fighters
followed an attack record with zero ticks left. In the original traces,
236 released inputs selected Uncrouching, 16 held down and selected
Crouching, and 24 selected TurnStanding. The other 184 selected a
directional fall through `j.Anim_EndBranch`. Local speed in slot `0x9e`
was negative for all 120 backward falls and positive for all 64 forward
falls, including 24 that reached Double's forward loop on that tick.

The following right-facing P1 mirrors show the last attack and each
move entered on the indicated tick. Cerebella's extra turn came from
a separate group of eight crossing cases.

| Fighter | Input ID suffix | Tick | Move sequence | Observation |
| --- | --- | ---: | --- | --- |
| Annie | `c-hp.whiff.r` | 53 | 137 → 21 → 23 | Down held through Stand |
| Big Band | `c-lp-to-c-mp.cancel.r` | 63 | 124 → 22 → 24 | Down released before Crouch |
| Eliza | `j-hk.whiff.r` | 55 | 149 → 115 → 103 | Local speed −7 |
| Marie | `j-mk.whiff.r` | 52 | 131 → 108 → 101 | Local speed +5 |
| Double | `j-mk.whiff.r` | 48 | 129 → 107 → 100 → 101 | Local speed +7 |
| Cerebella | `c-mk-to-c-hk.cancel.r` | 61 | 112 → 21 → 23 → 24 | Direction −1, facing +1 on entry to Uncrouching |

To inspect a sequence, replay the matching `<fighter>.vs-<fighter>.p1.`
row from the extended inventory through `RosterReference.run_case()`.
Use the counted emulator with `UC_HOOK_CODE` at `0049876D` (scan, actor in
EDI) and `0049CDF0` (move entry, actor in ECX). Filter to P1, then look
up the pointer at actor offset `0x2ec` in `point.tables.indices`. After
the successor's setup record writes slot `0x3a`, the fixture calls the
original scan again with the same input. Big Band's move 24 repeated
the scan on record 0 with 3, 2 and 1 ticks left before showing record 1.

### Floor support during recovery

The original record evaluator calls `004981D0` at `0049A93E`. Instructions
`00498208` through `0049821A` publish the support word at actor offset
`0x346` in slot 5. Entering a move clears the vertical offset in slot
`0x8e` at `0049CF55`. The support word keeps its previous value until
the floor step at `0049C840`. A fighter's origin can therefore be at
or below floor height while slot 5 still reads zero.

These right-facing P1 mirrors use heights relative to the floor. The
attack ended with zero ticks left. On the next tick, the end branch and
JumpFall both ran their immediate records with slot 5 clear.

| Fighter and input | Last attack tick, height, offset | Fall tick and move | Vertical speed after fall step | Landing tick and moves |
| --- | --- | --- | ---: | --- |
| Marie j.MP whiff | 48, 0, 32 | 49, 130 → 108 → 99 | −33 | 50, 42 → 43 |
| Squigly j.MK whiff | 50, −43.5, 82 | 51, 137 → 111 → 102 | −39 | 52, 46 → 47 |

Both floor steps returned support at height zero. The next scan read
slot 5 set and negative vertical speed, then the landing record cleared
the speed. Observer `93d575b9` landed one tick early in 88 streams
across Marie, Squigly, Valentine and Eliza. With the sampled support
preserved, observer `4ec4e588` matched the landing in all 88 streams.
Of those, 84 matched throughout. The four Marie j.MP block cases
against Filia still differed on the defender at tick 60. The original
showed Filia in move 29 while the host showed move 360.

### Filia turning under Parasoul

The four `parasoul.vs-filia.p{1,2}.j-b-wk-descent-block.contact.{r,l}`
inputs start 180 units apart with both meters at 500. P1 starts at
x = 1500 facing right or 2250 facing left. The facing suffix describes
P1. The table gives the original masks in character order. Parasoul
holds the jump mask on ticks 4–7 and presses the attack mask on tick 22.
Filia holds her direction from tick 22. Other inputs are zero.

| Parasoul slot, P1 facing | Jump | Attack | Filia | Tick 27 x, Parasoul / Filia | Tick 28 x, Parasoul / Filia | Filia x on tick 29 | Filia x on tick 30, held / released |
| --- | ---: | ---: | ---: | --- | --- | ---: | --- |
| P1 right | 10 | 129 | 1 | 1640 / 1644 | 1647 / 1638 | 1633.5 | 1629 / 1630.5 |
| P1 left | 9 | 130 | 2 | 2110 / 2106 | 2103 / 2112 | 2116.5 | 2121 / 2119.5 |
| P2 right | 9 | 130 | 2 | 1540 / 1536 | 1533 / 1542 | 1546.5 | 1551 / 1549.5 |
| P2 left | 10 | 129 | 1 | 2210 / 2214 | 2217 / 2208 | 2203.5 | 2199 / 2200.5 |

The points crossed on tick 28. The original scan on tick 29 saw range
9, threat 1 and Parasoul's slot 5 clear, so standing pre-block failed.
Filia entered TurnStanding 24 from WalkFwd_Loop 27. Record 0 set
`0x3a` and copied direction `0x17` to facing `0x38`. The scan repeated
on the same input. The walking links require a horizontal direction,
with no attack button requirement. Attack commands have higher priority.

The counted original replay ran all four inputs with each of three
Filia controls on ticks 29–31. Positions above are after integration.

* Continuing the hold entered WalkBack 29 on tick 29, record 1, pose 71,
  with 2 ticks left. Filia moved 4.5 units in the held direction.
* Releasing to neutral stayed in 24, record 1, pose 50, with 3 ticks
  left. Filia carried the previous 4.5 units on tick 29. On tick 30
  she moved 3 units while the held case moved another 4.5.
* Reversing direction entered 26 then 27 on tick 29, record 1, pose 59,
  with 2 ticks left. Filia moved 6 units in the new direction.

Observer `49669b5e` matched all four held-direction streams against the
original for 118 ticks each (472 ticks total), including the restored
replays. Filia blocked on ticks 36, 44 and 52 in each stream. The
neutral and reversed inputs above are original-only controls.

### Throw and hit reference details

On Parasoul's LP+LK after four idle ticks, the original captured on tick
11. A defender input on tick 24 still selected `s.ThrowTeched` on 25.
Input on 25 was too late. With the four-tick jump and four further idle
ticks, the corresponding air ticks were 19, 32 and 33. The victim's
`Throw_Stun` override writes slot `0xa9` after the owner's transition
scan. The next scan tests that latch with the remaining `0x81` timer.

The original sprite-point lookup at `0044D100` has six named selectors.
The [anchor initializer](../scripts/roster_anchors.py) supplies Head,
Shoulder, Knees and Feet alongside the original fixture's Hips and Victim.
For Parasoul's right-facing air throw from x = 1500 at gap 95, the
Shoulder lookup gives victim coordinates (1560, 457) against herself and
(1603, 296) against Filia on tick 19. Comparisons from before that
initializer require a rerun for affected captures.

The [Umbrella throw adapter](../scripts/roster_throw_camera.py) runs
`00498423` through the stores preceding `00498456` before the held
owner's command scan. These instructions copy the live camera edges
from scene offset `0x23c` to actor slots 15, 16, 18 and 17. Without
this update, Umbrella's success marker computed a correction against
zero edges. In the right-facing P1 mirror at gap 95 the original
camera published left 907, right 2187, bottom 25 and top 745 on tick
19. The deferred displacement became zero. On tick 20 the points
remained at x = 1497 and 1954. The earlier fixture gave 894 and −63.

Both assignments and directions against Umbrella and Filia agreed
for eight aerial techs of 177 ticks. The eight successful grab probes
agreed through tick 71 and stopped on child 64 at tick 72. The Big
Bubble can capture and change the victim's state. It requires its own
simulation. No completed-grab result follows from those prefixes.

In Umbrella's ground throw, the first Chomp on tick 43 deals 800
damage and sets the owner's stop to 5. P2's capture previously skipped
the countdown. Both sides now run the same native frozen scan. Record
3 stays at four remaining ticks through tick 48. The owner advances
again on 49. The ground tech reaches move 191 before Chomp and has
no hit-count increment. Air throw increments the count at entry to 198.

The ground release test isolates record 10 of `s.ThrowFinish` on an
already linked pair. The ordinary replay stops before child 74, so the
test assigns the later record directly and executes its original script
and variant conditions. With 14,700 life the victim retains stop 3 and
stun 120 after native unlink. The scene traversal at `0058C040` through
`0058C1EE` receives the measured before and after snapshots in place
of its actor callbacks. It visits the owner first in either assignment.
The victim's first three isolated frozen scans produce stop/stun pairs
of 2/120, 1/120 and 0/119. This tests update order and slot transitions
without resolving the intervening Big Bubble and drip effects.

At `0049F165` the original selects the incoming script using stance,
support and vertical velocity. A grounded body that already has upward
velocity can receive the airborne response during hitstop. The contact
fixture installs two distinct pointers in the descriptor, reads back the
selected pointer at victim offset `0x380`, and executes that list at the
incoming marker. Projectile predicates retain their linked comparisons.

The original selects descriptor `+0x20` when the victim's integer
stance in slot `0x3e` is 2, support in slot 5 is nonzero, and vertical
velocity in slot `0x9f` is at most zero. Otherwise it selects `+0x1c`.
The Filia regression hooks the actual loads at `0049F1AD` and `0049F1EB`
on both facings, independently of the stored pointer.

| Ringlet to Gregor delay | Spike contact | Gregor contact | Victim velocity at second impact |
| ---: | ---: | ---: | ---: |
| 19 ticks | 130 | 132 | 16 before, 8 after |
| 31 ticks | 34 | 144 | 16 before, 8 after |

At the first impact the three inputs are (2, 1, 0) and the projectile
launches the victim. Gregor hits move 272 while the victim is still at
floor height. The inputs are now (1, 1, 16). The branch at `0049F176`
already selects the airborne list on stance alone. The original stores
its pointer at `004A0370`. Gregor sets the vertical velocity to 8,
leaving 14,750 life and 4 ticks of stop. The former support-only fixture
selected the grounded list and reported zero velocity in all four cases.
All six Ringlet-to-Gregor probes matched after the host preserved the
pending launch, including the two earlier startup cancels.

The [Filia contact regression](../tests/reference_moves_test.cpp) replays
the first 133 inputs of `ringlet-spawn-to-gregor.super-cancel.r` and
`.l` at gap 95. The original trace key begins with `c35a9f74`. Both cases
matched on observer `6fd782f7`. The two horizontal speeds below are for
right-facing and left-facing P1, respectively. P2 remained at height zero.

| Tick | Hits | P2 pose | P2 stop | P2 horizontal speeds | P2 vertical speed | P2 life |
| ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 131 | 1 | 757 | 27 | +9 and −9 | 16 | 14,900 |
| 132 | 2 | 729 | 4 | +24 and −24 | 8 | 14,750 |

The host's `blockbuster_hit_reaction()` chooses the air list for positive
ground clearance or positive vertical velocity. These probes exercise the
velocity case. They leave open what happens when stance is 1 at floor
height with zero or downward speed. The original tests stance explicitly.

### Limits on visual effects and misses

The [point-only adapter](../scripts/roster_visuals.py) handles two
previously unsupported situations. These comparisons record neither
the lifetime of a visual effect nor a successful contact with an
unimplemented post-hit child.

* Parasoul's Quake M/H and SnapOut and Umbrella's Falling Bomb and
  Retina Reflector name children that the contact fixture cannot spawn.
  It can still measure an attack at distance. Every pair of native
  attack and hurt rectangles from `0049E350` must be strictly disjoint,
  and the native contact routine must return a miss. An overlap still
  stops the reference. The first post-contact child read at `004A11C1`
  runs on a connected jab control and stays unexecuted in the Quake
  distance test. A later interactive child, such as Umbrella 67, still
  ends the measured prefix.
* Umbrella's j.HP landing splash 42 can recursively spawn itself.
  The adapter checks its frames, variants and scripts for purely local
  writes and no random operands, callbacks, other children or attacks.
  All referenced sprites must have empty attack, hurt and push groups.
  Hungern Rush effect 47 consumes random draws and remains excluded
  from this exception.

The cache key includes the adapter for Parasoul and Umbrella. Earlier
unaffected traces can be reused. The explicit post-hit and splash stops
above require fresh original measurements.

The separate [animation flag audit](../scripts/roster_animation_flags.py)
covers selected effects of Ms. Fortune, Double, Painwheel, Valentine and
Robo-Fortune. Their scripts write only local state and owner flag 18,
plus owner flag 19 for Double's and Painwheel's paired effects. Flag 19 remains
gameplay state in Ms. Fortune's Headsplosion and Valentine's Operation.
The playable point moves must have no reads of the audited flags, including
their command predicates, variants and tick scripts. The same check
applies to Fortune's head. A candidate with a sprite box, a hit, a child
spawn, a random operand, a scene callback or another external write
stays outside the exception. Only explicit prior stops on an audited
child are eligible for new measurements with this adapter.

For example, Ms. Fortune's DashBack reaches child 13 on tick 13.
The point replay continues through recovery after the audit. The
forward air dash also changes owner bit 14 and spawns 55. This falls
outside the visual exception. The [child adapter](roster-entities.md)
now runs child 14 and its descendant. Valentine 19 has nonempty sprite geometry and stays
unsupported. These point probes make no claim about the animation of
the excluded effects or the independent head's combat behavior.

## Umbrella mirrors

With `umbrella-moves-test` and `skullgirls-foit-dump` built in the chosen
directory, run all three probes. Each caches original-only traces separately
from the observed practice replay and writes `report.json`, `host.txt`
and `inputs.txt` under its output folder.

```powershell
python -B scripts/roster_hunger.py --build build/parity-release
python -B scripts/roster_hunger_actions.py --build build/parity-release
python -B scripts/roster_umbrella_intro.py --build build/parity-release
```

The Hunger test seeds the gauge and teeth on the first tick. The original
child's own scripts mutate the idle owner's gauge, rate and tier. Trials
cover both slots and both facing directions at all four teeth settings,
the 222-to-223 boundary, the variable middle boundary and 999-to-1000
saturation. Longer default trials check timer expiry. The comparison
includes both manager clocks. The active test adds normal and held taunts
and a missed Bite at starting hunger 0, 444, 810 and 1000. The original
rotation scan at `004A3810` consumes the mask history. Every active Bite
frame must have disjoint attack and opponent hurt boxes. Starving trials
must reach the meal branch and reduce hunger. These tests exclude a Bite
on contact, team changes, reactive modifiers and HUD rendering.

The first active probe differed in 24 of 48 cases. For the ordinary
taunt at initial hunger 444, tick 42 reached 504.119934 in the reference
and 501.119934 in the host. The immediate loop marker executes the tick
override as well as the visible record. Then the timer decrements once
after the final script. The regression checks the two increments, the
remaining timer and a separate s.WP override gated by slot `0x3a`.

The entrance test starts directly at the chosen clip and follows the
first 185 ticks. It compares the owner and the held prop in all three
entrances. Snack also tracks Hungern's bite, the hand and the ice cream.
The spawner flag read by operand `0xb0` controls the release. On tick 68
the hand hides and the snack moves 95.5 units back and 208 up. Wave Hi
tracks the walking figure, canopy and spark. Float Down tracks the
descending proxy. The native frame override at
`0049BC25` selects the held sprite from the one-based cursor. The test
checks the host's spawner relationship and relative drawing order. The
fixture assumes a zero-offset attachment for the walking canopy and
withdraws the destroyed spawner's move categories from its child's
predicate. The installed entrance tables contain no separate child
named rake. The test does not compare rendered pixels, all random food
choices, pre-round choice randomness or the complete handoff to gameplay.

In the initial Float Down replay the first vertical difference was one
float step at tick 47. At tick 172 the host continued below the floor
while the original had landed. Applying the authored floor response to
the descending proxy corrected both the landing and horizontal endpoint.

The W21 Windows Release observer `umbrella-moves-test.exe` (SHA-256
prefix `40a07501`) repeated the W19 result (`d5cf3661`) on the same
cached original traces. All 176 cases matched over 9,964 owner ticks.
The final column counts each observed prop separately.

| Probe | Cases matched | Owner ticks | Additional prop ticks |
| --- | ---: | ---: | ---: |
| Passive hunger | 116/116 | 2,512 | — |
| Active hunger | 48/48 | 5,232 | — |
| Entrances | 12/12 | 2,220 | 4,940 |
