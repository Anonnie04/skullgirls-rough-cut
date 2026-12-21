# Parasoul and Peacock projectile checks

These scripts drive two solo points on the 3,750-unit flat stage. Each probe
runs in P1 and P2 with both physical facings against the same character and
against Filia. The installed executable runs offline in Unicorn. The probes
use the same static FOIT exporter as the other comparisons. Neither oracle
reads back a trajectory, a collision, or a camera edge from the simulator.

Run from the repository root in a configured Windows developer shell.

```powershell
cmake --build build/parity-release --target skullgirls-foit-dump parasoul-moves-test peacock-moves-test foit-script-test
python -B scripts/parasoul_projectiles.py --check-order
python -B scripts/verify-peacock-projectiles.py
```

The runners read the original image and runtime data without opening a game
window. Results and private reference caches go under the chosen build
directory in `parasoul-projectiles`, `peacock-extended`, `peacock-weight`
and `peacock-supers` for these commands. Each report
records the simulator digest, source digests, dependency versions and the
first divergent frame. The original cache key covers the image, archive,
exporter, comparison code and emulator version. Rebuilding the gameplay
binary alone leaves the original cache valid. Use `--fresh` to bypass it.
The gameplay trace is always regenerated. The order check replays all
streams in reverse order. Each float compares at single precision.

The [Peacock verifier](../scripts/verify-peacock-projectiles.py) replaces
the 32 host-only diagnostic rows with the corresponding results of the
two additional fixtures. It writes one row per input ID in
`peacock-combined.json`. It checks that the same executable was used for
all three replays and that the source, image and data hashes still match.
Use `--reports-only` for that check and merge without another replay.

## Wider roster recheck

The W42 Parasoul probe (`6aa6d6c458deb73a25197956252c1b851ca8abb6684086f01718ac5fc776f980`)
matched all 464 cases, 25,408 ticks and 18,856 child samples, including
the reverse-order replay. The W43 Peacock probe
(`98c10181dee3ac1b1ffe6400807316fde60354313b3a3937e158e74221948d16`)
matched all 232 distinct cases, 67,704 ticks and 70,718 child samples.
The deduplicated result also checked 60,184 restored ticks. The three
Peacock families contribute 200, 8 and 24 cases respectively.

Two older reference assumptions affected these checks. The native
taunted weight emits the ball from the current record before a later
override changes the aim and delay (0049ADBA before 0049AE9A).
The eight delays are 0 through 49 in steps of seven. At the factory
branch 0049A60D, zero in slot 3A defers the child's first animation.
The caster can still advance the unmasked Lenny during the flash.
His first vertical velocity is about −2.3333333. The native velocity
range 0049B8EF–0049BB7D and factory branch are exercised by the
dedicated test below. After measuring those corrections the W42 host
still differed on the 16 Argus and Goodfellas streams. Deferring the
first marker of children 48 and 19 resolved those differences on W43.

The W46 optimized builds repeated both runs using the same independent
reference samples, including reverse-order checks. Parasoul
(`fe8d63c3a9f410781e3c359e6e76d6c69a9b101946e76904e5362c30ae824832`)
and Peacock
(`0a0028f27cd789c78f3efafbdd1747f7b7f5ba719c0395200aa28565ec029a63`)
retained all 464 and 232 matches and the same sample counts. The W46
reports are `parasoul-projectiles/report.json` and `peacock-combined.json`
under `build/agent-character/p14/release/final46`.

```powershell
python -B tests/roster_peacock_emission_test.py --dump build/roster-w42/skullgirls-foit-dump.exe
python -B scripts/parasoul_projectiles.py --build build/roster-w42 --out build/agent-character/p14/release/parasoul-projectiles --check-order
python -B scripts/verify-peacock-projectiles.py --build build/roster-p10-dev/pc43 --out build/agent-character/p14/release
```

## Parasoul

Use `--group toss` or `--group brigade` to rerun one family. Group results
are saved as `toss.json` and `brigade.json`. The combined run writes
`report.json`. Tick zero is the button edge at the end of the quarter
circle. The preceding six neutral ticks and two direction ticks are setup.

| Check | Cases | Compared ticks | What is measured |
| --- | ---: | ---: | --- |
| Napalm Toss | 432 | 18,688 | Startup, recoil, recovery offsets, trajectory, horizontal exit test and conversion to a set tear |
| Motor Brigade | 32 | 6,720 | Super command, meter, six independent bikes, six contacts, hitstop, target travel, normal camera center, gameplay boundary center and removal |

The optimized Windows test build with SHA-256
`7a8ddca45926a33e7da1446452cb2c0ceeb662034bf8ba11c1ca44db496ca530`
matched all 464 cases across 25,408 ticks and 18,856 child samples.
The result was stable in reverse order. The run reused 464 cached reference
traces. These supplemental fixtures overlap neutral combat coverage and
should be tracked separately.

### Napalm Toss

The original starts at the selected strength's entry, move 186–188 or
198–200. Host motion is requested via the practice input buffer. The air
setup fixes the initial height at 450.5 immediately before the edge.
Three releases cover a tap, an in-flight release and holding beyond
landing. Each repeats at an integer start, a moving fractional start and
a fractional start near the rear wall. The camera is computed by 0057F150
from the original point positions and both installed camera boxes. The
launcher uses 0049C840 with the current limits and pending displacement.
The flight uses the original spawn, clock, script, motion, floor and edge
routines from [the earlier toss probe](../scripts/original_toss.py).

The checked interval includes the first 37 grounded or 43 airborne owner
ticks, plus any remaining flight through setting. The child comparisons
end on the setting tick. The original does not choose the input command
in this fixture. Ignition, expiry, repeat tosses and interactions with
another projectile need separate comparisons.

In the stationary right-facing medium hold against Filia, Parasoul starts
at 1,600. The original and host move back 29 units during startup and
finish 52 units forward. Tick 12 launches at X 1,691 with velocity
(13, 39). Tick 64 reaches the floor at X 2,354.847900390625. Tick 66 sets
the tear at X 2,354. Removing the startup offset would break this case.

### Motor Brigade

The installed combination is move 224, `s.Phalanx`, with six instances of
child 60. The older [Egret Charge comparison](projectiles-and-menu-2026-12-14.md#tracking-launches-and-egret-charge)
uses a different move and child. The new probe follows the full measured
210-tick stream at four starting arrangements, including both stage
corners and a 1,260-unit separation. Source and target positions come from
the paired native replay. Each bike has a separate clock, script slots
and contact latch. 0049E470 checks hits with the actual sprite rectangles.

In the right-facing 400-unit Filia case starting at 1,600, the first
difference was victim hitstop on tick 61. The native response gave 9 and
the simulator gave 4. The response copied a category hash into slot 5D,
queried the defender's current move through that same slot, and selected
a shorter stop for a matching pushblock category. The host had no category
list for that projectile response and only supported literal hashes in
the query. [The opcode test](../tests/foit_script_test.cpp) now exercises
both outcomes. At tick 69 a second hit arrives with positive launch
velocity before the target leaves the floor. The original chooses the
airborne response at 0049F165. Reading the actual pointer written by
004A0370 or 004A0C6D corrects the former support-only reference selector.

After those corrections, the target first moved at tick 108 in the
original and 109 on the host. The hit dispatcher needed to enter the
first sweep reaction record on contact, before hitstop. That timing also
controls subsequent camera tracking. The check covers ordinary successful
hits and a flat stage. Pushblock contacts, assists, armored targets and
other stage geometry remain outside this projectile fixture.

## Peacock

### Current combined measurement

The optimized Windows test build with SHA-256
`eca0e24778435468e9d030d2e77aa59511217681ee9e4a4aa1a563bebf945f5e`
matched all 232 native projectile comparisons.
All 67,704 paired ticks and 70,542 child samples were checked. The host
also reproduced 60,184 checksums after restore and gave identical
observations in reversed order. These counts already include the weight
and super probes. Peacock remains partial.

| Fixture | Matches | Different | Paired ticks |
| --- | ---: | ---: | ---: |
| Single and repeated shots, jumping kicks, teleport and items | 200 | 0 | 48,184 |
| Taunted weight | 8 | 0 | 5,760 |
| Argus | 8 | 0 | 3,040 |
| Lenny | 8 | 0 | 5,760 |
| Goodfellas | 8 | 0 | 4,960 |

The original and host each score 32 hits in every Goodfellas trial.
All 232 original traces came from validated caches. These results
cover the paired command streams below. They do not establish general
parity for every possible summon interaction or team configuration.

### Fixture scope

The export contains 14 child definitions with hit descriptors. The script
discovers them from the root's child tables, including conditional frames
and per-tick overrides. The host records child IDs, spawner links, timing,
position, velocity, pose, armed damage and contact state. A snapshot at the
first combat child is restored, and every subsequent netplay checksum is
checked through the end of the stream. A successful replay alone is not
an original comparison.

| Child | Probe | Original coverage |
| --- | --- | --- |
| 9 | Standing heavy punch | Projectile through removal |
| 22 | Bang, including both extensions | Projectile through removal |
| 28, 29, 30 | George, kart and plane | Flight, live hit, owner presence flags and removal |
| 8, 17 | Jumping medium and heavy kicks | Live hits, repeated attacks and removal |
| 26 | Punch follow-up to heavy teleport | Position, delay, hit and removal |
| 33 | Three item distances with three hold times | Selection, shadow, armed misses, hits and removal |
| 39 | Taunt weight | Separate comparison of the weight and eight secondary balls |
| 49, 51 | Argus primary beam and barrage | Seven linked segments and 30 nested emitters |
| 52 | Lenny | Fuse, both points, limiter and final removal |
| 57 | Goodfellas from a successful throw | Throw contact, nested summons and explosion |

The initial 104 paired probes use a six-tick neutral lead-in, gaps of 510 and
1,000 for single projectiles, and gap 510 for the triple Bang with seeds
0, 12 and 19. Tick zero is the first neutral tick. The oracle runs the
original point selector and reaction records as well as child scripts.
It checks the requested
action, actual projectile contact count and removal. George owner flags
25–27 are sampled through the original operand dispatcher.

An earlier optimized Windows test build with SHA-256
`7ca2cba22704240c682dccc87db74b90d8b6d253e38f707cf89c9c5fe15478c9`
matched all 200 paired probes across 48,184 ticks and 28,090 child samples.
This includes 96 jumping kick, teleport and item streams added to the
initial set. The run measured all native traces afresh. The host reached
each requested target across all 232 streams, observed all 14 attack
definitions and reproduced 59,216 ticks after rollback. The result was
stable in reverse order.
The remaining 32 diagnostics are the same eight cases in
`peacock_weight.py` and 24 in `peacock_supers.py`. Count each stream once.
The individual runners and verifier exit with 2 for unsupported coverage
alone and 1 for differences.
The generated `report.json` keeps both kinds distinct.

### Bang random sequence

The native roll in child 22 controls the selected flight record, the
gravity in Death and the upward velocity on contact. The earlier
single-projectile probe omitted that random draw. With the original
0048BE70 draw enabled, a right-facing triple shot against Filia at gap
510 with seed 0 first diverged on tick 42. The second bullet selected
record 6 in the original and 2 in the host. The host had assigned a new
Xorshift sequence to each child. Bang now consumes the existing match
random stream once per authored draw. The stream's state is already
saved and restored with the match. Item selection, the weight's ball
offsets and the Argus emitters use that stream too. Other effects retain their existing
generators. A full match can consume draws elsewhere.

The projectile checks compare visible Bang pose indices as well as frame
records, gravity, launch and post-impact travel. Pixel rendering and
unrelated ambient effects remain outside these probes.

### Jumping kicks and heavy teleport

The original hit call writes the projectile's pause to slot 34. At a gap
of 260, the jumping heavy kick strikes Filia on ticks 74 and 80 and
Peacock once on tick 76. The separate hit flag at bit 1 remains set
through the five-tick pause. The Loop script consumes that flag and
increments AB, entering Loop_End at two hits. The former host updated
the numeric counters alone and stayed in Loop at tick 87 against Filia.
The heavy teleport follow-up has a nine-tick pause after its tick 92 hit
against Filia at a gap of 490.

### Dropped items

The probe shares the owner's input history with the shadow and reads
the native camera's upper edge. The shadow temporarily writes its charge
to B0, creates child 33, then restores B0. The oracle dispatches the
item's choice predicates before the next record. It checks the selected
item, activation, gravity, horizontal facing, pose, flight, collision,
despawn and owner flag 23. The preselected seed exercises Fish and Safe.
The light and heavy positions miss at one and 90 ticks of hold. The
180-tick light drop also connects. A miss requires an armed object
through removal and zero contacts on both sides.

For P2's 90-tick release, the native turn on tick 100 chose Fish while
the per-child generator chose Jippo. At gap 510, a tapped medium drop
turns Filia on tick 44 into s.HitHigh1. The renderer's facing lookup
skipped the high reactions, poses 694–701. A scripted Peacock defender
faced the incoming item through recovery, then turned back toward the
opposing point on tick 79 in the original. The host held the old
direction for one more tick.

### Taunted weight

The standalone weight replay attaches the immediate spawner before
dispatching the nested script. All eight balls receive independent
timers and native collision tests. With seed zero, the initial item
draw is followed by signed local velocities −187, 97, −192, 47, −151,
144, −173 and 114. The horizontal displacements have the opposite signs
for a right-facing Peacock because the weight faces back toward her.
The first hit against Filia is on tick 387. The original keeps the
victim grounded through tick 409 and launches her 23 units on tick 410.
The previous fallback launched her 11.5 units on tick 402, bypassing
Floorbounce_Land_ForReal. This comparison uses the same weight scenarios
as the extended probe.

An earlier optimized Windows test build with SHA-256
`cfca93597b8c3b55f2d1de7cc501b1aa3428211f0ecda82cc424cbd351c1f98d`
matched all eight weight cases. Peacock scored nine actual hits in each case.
The replay checked 5,760 ticks and 14,992 child samples, with stable
reverse order and 4,552 ticks reproduced after restoration.

### Supers

Run `python -B scripts/peacock_supers.py --check-order` for all 24
cases. Add `--group argus`, `--group lenny` or `--group goodfellas` to
write a separate group report. The Lenny stream includes 120 additional
neutral ticks because the bomb is still present at tick 599.

At gap 510, the host and the installed game registered six Argus beam
hits against Filia. The first emitter on tick 157 then drew
two random values and selected local velocity (−24, 173). The old host
used (104, 302). The second native emitter used (8, 252). The nested
child 51 is initialized at the emitter's position.

A later Argus difference began at tick 185 against Filia. The previous
airborne high hit had to enter its reaction on contact before the next
projectile could test her hurt boxes. Entering the code 4 reaction on
impact resolved all eight Argus comparisons, including a one-unit
camera displacement in the mirror match.

Lenny's release adds two to the opposing pause and another one while
Peacock is the point character. The resulting three ticks of stop
persist from ticks 84 through 91. A missing point flag suppressed the
extension. Deferring that write until both point clocks had advanced
then caused a P1-only increase from three to ten. The secondary child
53 limits team meter and exits during its owner's hitstop. The fixture
initializes the Lenny name check at 0041DE70 before using 0049E470
against both points on the same tick. In the 380-unit Filia probe,
Peacock enters move 252 and pose 789 on tick 497.

Filia's wakeup tests the current direction to the opponent. Move 412
enters 398 and then 4, whose script copies slot 17 to facing slot 38.
After the left-facing launch the gameplay boundary center is 1,877.
Filia's camera box extends 44 units behind and 53 ahead. The minimum
legal X while facing right is 1,216. Using the stale direction in the
recovery step briefly clips X to 1,225 before returning to Stand. The
reaction adapter now refreshes the direction for authored launches.

The Goodfellas fixture begins with a normal grounded throw. It uses the
shared named anchor setup and the original throw damage dispatcher.
At gap 118, the right-facing P1 against Filia enters move 148 on tick
13. Move 149 checks the three-bar threshold and leads to move 208 on
tick 40. The move spends meter through the team slot. The original
caster's flash remains active through tick 80. Its own records continue
while the prop already on screen waits. The child mask is measured with
0049A5CE at creation and 0058C91C and 0058C8B4 on the stage transitions.
The fixture also follows the summoned assistants' writes to the owner,
the bit 20 explosion signal and the final strike from child 57.

During the flash, prop 19 waits while children 54 and 55 inherit their
caster's unmasked state when they appear. At tick 41 their Y coordinates
are 285 and 760. When the stage mask changes the temporary status ends.
Rollback copies and hashes the inherited status on the effect. This
restored the expected 32 hits in both player slots and facings against
Filia and Peacock.

### Goodfellas timing

The same eight 620-tick streams can be rerun in isolation with
`python -B scripts/peacock_supers.py --group goodfellas --check-order`.
Compare the whole timeline even when the final number of hits agrees.

* On tick 90 prop 19 entered move 2 in the original and move 1 on the
  earlier host. StartState ends on three
  immediate records and Loop begins with another. The transition to
  SuperLoop reads the parent's slot 48. Rescanning the prop's links
  during the immediate sequence restored that transition.
* On tick 220 in the right-facing P1 sample against Filia, Peacock's
  move 210 enters pose 491. Both original points move from X 2,106 to
  2,031 for this tick. The original target returns to 2,106 on tick
  221. The earlier host target stayed at 2,106 throughout. Neither pose 490
  nor 491 has a Victim point. Move 210's per-tick variant computes
  `70 = (AA − A0) × 38`. In the original, record index 5 puts 2,031
  in A0 and 75 in 70. The call at 004984B0 stages −75 in CA. The
  immediate pass for index 6 rereads the previous X of 2,106 into
  A0 and sets 70 back to zero. CA stays −75 through the movement pass.
  Tick 221 starts at X 2,031, so 70 returns to 75. Both facings
  produced this sequence in the original. Beatdown_End now stages
  offsets on immediate records. Child requests use floor-relative
  height. Omitting that conversion spawned the bomb 64 units above
  the floor on tick 225 and delayed its contacts.
* The explosion at tick 394 already places Filia in move 295 and
  Peacock in move 318, both at frame index 0 of Hit_Sliding with
  reaction code 9 and ten ticks of stop. The original spends ticks
  405–407 on that same four-tick record. On tick 408 the next
  immediate sequence stages −60 in CB. At Y 17.5 and vertical speed
  −5.5, the floor intersection occurs 17.5/65.5 of the way through
  the 38-unit horizontal step. Filia reaches X 2,230.152587890625 and
  Y 0 in the right-facing example. The earlier host still had Y 12.
  Entering the reaction on impact restored the floor timing.

## Separate Peacock point checks

These rows belong to the roster report. They do not add cases to the
projectile totals. The focused point replay used `filia-trace.exe` with
SHA-256 `49669b5e88c2506f047c438a1435b8bef64b7ae7ecb655287f2654bff7e55200`.
All 16 ground throw escape cases, eight air grabs and 16 heavy teleport
cases passed with the intended outcomes.

* **Ground throw escapes.** In the mirror match the victim's position
  used to diverge on tick 29. Move 155 sets slot 8E to 46, placing
  the support point above the sprite origin. The original takes both
  origins from Y 1 to −4 and down to −46. The released victim's
  reaction now preserves that offset when publishing its height.
* **Air grab.** At tick 86 of the right-facing P1 release, 004978C0
  reads the new Throw_Stun sprite with the preceding record's scale.
  Slot A4 remains zero when using the Hips point on Peacock pose 907
  or Filia pose 840. The original puts both victims at X 1,460.
  Changing only A4 to one before that call reproduced both earlier
  host positions, 1,480 and 1,503. The new pose now takes effect
  without replaying the scale reset during release.
* **Heavy teleport.** After the crossing, the mirror defender's Stand
  record compares the old facing in 38 with the new opponent direction
  in 17. Keeping that distinction lets TurnStanding 24 play its authored
  marker, beginning on tick 32 for a tap and 122 on the release probe.

### Airborne guard order

The first eight j.LK attempts reached move 135 without blocking. The
earlier host disagreed on the first player's record at tick 52 when
Peacock attacked as P2. Both fighters had landed on tick 51. The
original reads physical support at actor offset 346h and copies it
to script slot 05 at 00498208–0049821A. The floor routine at
0049C840 updates physical support separately.

A W51 replay against the original now follows both paths. When P2
attacks, the P1 defender enters JumpLand_N 42 for Peacock or
JumpLand 41 for Filia. In the opposing order the defender displays
standing preblock 383 or 360. All 136 ticks agree in each trial.
These are matching original misses.

The eight descent controls start at a gap of 80 and use the kick at
tick 22 against a grounded defender. All enter move 135, block three
contacts beginning at tick 32, and agree through 118 ticks. The
[guard regression](../tests/roster_peacock_guard_test.py) compares
all 2,032 original ticks with fresh uninterrupted and restored
playback, across both player assignments, both facings and both
eligible opponents.

```powershell
python -B tests/roster_peacock_guard_test.py --reports build/roster-full51 --build build/roster-w51
```
