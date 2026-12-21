# Native actor state during spawned contacts

The original replay for [the first spawn survey](roster-spawn-results.md)
omitted three pieces of actor state. These changes affect the original
measurements. The host is evaluated against those measurements separately.
All ticks below start at zero. Opponents are the same fighter or Filia.
The [regression audit](roster-spawn-regression.md) checks the original
prefixes, input identity and which cases can change. The separate
[Parasoul notes](roster-tear-chain.md) cover friendly tear contacts.

| Native check | Remeasured inputs | Changed timelines | Unchanged controls |
| --- | ---: | ---: | ---: |
| Peacock Item Drop | 104 | 8 | 96 |
| Robo-Fortune ground and air lasers | 72 | 48 | 24 |
| Umbrella point throws, misses and escapes | 72 | 24 | 48 |

## Peacock's weight and spike balls

At `0049A308..0049A31A` the original copies facing and team from the
immediate spawner. The weight (child 33) has turned by the time it emits
the balls (child 39). Its live slot `0x38` is -1 on tick 412 in the P1
right-facing mirror. The old replay used its initial +1. The
[adapter](../scripts/roster_weight_facing.py) runs the original copy for
the known zero-offset initializer, which reads neither slot. Each spawn
retains its single random draw. An unfamiliar initializer stops the replay.

The request at `0049ADBA` precedes the sign and delay updates at
`0049AE9A`. The eight delays run from 0 to 49 in steps of 7. On tick 412
the P1 mirror has X positions 1926, 2088, 1834, 2251, 1927, 2189, 1913
and 2136 in creation order. The first height is 1369 and the remaining
seven are 706. These positions supersede the earlier
[spike ball measurements](roster-spawn-contacts.md) for this setup.

At gap 490 the weight sends the victim upward at 23 on tick 385. The
second hit comes on tick 420 in the mirror and 422 against Filia. Both
have 14,000 life and 11 hitstop ticks after that contact. The final
counts are eight hits in the mirror and seven against Filia.
Windows traces `8614437c` and `f78d1730` each matched the eight heavy-drop
streams across 5,048 ticks. Both matched eight Goodfellas and sixteen normal
or minimum-meter Argus Agony streams. Eight further below-threshold Argus
inputs agreed frame by frame but missed the requested rejection outcome.

An impact counter alone does not set the projectile's local flag 1.
The original writes contact bits at offset `0x364`. For Peacock's jumping
heavy kick, the incoming script explicitly writes flag 1 through the
last-contact actor. The `--contact-flags` mode of
[peacock-moves-test](../tests/peacock_moves_test.cpp) checks both paths.

### Direct test controls against Filia

For the Goodfellas regression the point starts at 1620 facing right or
2130 facing left, with a 118-unit gap. After the throw cancel, move 208
record 5 emits helpers 54 and 55 together. Their slot `0x3A` is zero.
Running `0049A60D` on each newborn returns through `0049A630`, skipping
the immediate update call at `0049A62B`. The scene builds its active
pointer list at `0058BF55` before the action scan. The factory at
`0049A2B2` allocates from a separate pool at scene offset `0x17C`.

| Tick in the command replay | Child 54 height | Child 55 height | Native record and clock |
| ---: | ---: | ---: | --- |
| 39 | 300 | 800 | Unstarted, 0 |
| 40 | 285 | 760 | 0, 300 |
| 41 | 270 | 720 | 0, 299 |

Both helpers advance while the older prop is frozen. The host uses a
one-based record count and consumes the current tick before reporting
time left. Its first two displayed samples therefore have record 1,
poses 1717 and 1727 respectively, and 299 then 298 ticks left. The C++
test enters the throw directly and checks the same sequence relative to
the first spawn.

The separate Item Drop regression starts its random stream at zero.
In both directions the observed ball offsets in the weight's facing
were 187, -97, 192, -47, 151, -144, 173 and -114. The first ball
enters Fall on the emission tick. The other seven consume their first
delay tick at birth and enter Fall at offsets 6, 13, 20, 27, 34, 41
and 48. The native actor probe and the `--projectiles` trace on the W28
test executable agreed on these positions and event ticks.

## Robo-Fortune's beam hitboxes

The spawn at `0049A2B2` obtains a child through `005A83F0`. The constructor
at `00495FAC` passes 1 to `00491850`, which stores that byte at offset
`0x2D0`. The expression resolver at `0048BEE1` follows the spawner pointer
at `0x2E4` for operand `91:27`. A zero byte at `0x2D0` prevents the move
category lookup at `00491B43`.

Child 34 tests whether its spawner lacks category 1381060928. With the
same pointer, move and predicate, changing only the byte from 1 to 0 and
back to 1 gave false, true and false. This explains the early exit in the
old replay. The [adapter](../scripts/roster_laser_tags.py) initializes
the byte on emitters 33 and 36. Their original transitions choose when
to remove the beam. No range or hit frame is supplied to those transitions.

Light and medium standing lasers first hit on tick 24 at gap 780.
Heavy uses a travelling hitbox. In the right-facing mirror the first hit
is on tick 31 at gap 350, 32 at 500, 34 at 650 and 36 at 780. Against
Filia at gap 780 the heavy contacts occur at 37, 42, 47, 52 and 58.
Windows trace `f78d1730` matched all 72 laser cases for moves 162–167,
covering 14,016 ticks. The super laser is outside this group.

## Umbrella's point release

The [native test](../tests/roster_release_stop_test.py) snapshots the
actors before and after the owner's measured action, substitutes that
one action in the scene traversal at `0058C040`, and executes the
victim's original call to `00589530`. Both player orders visit the victim
after the owner unlinks. The victim call proceeds through `0058C103` or
`0058C1A8` and subtracts one stop tick at `00499A9E`. The owner supplies
3 and the victim ends the tick with 2. Stun remains 120.

The [adapter](../scripts/roster_release_stop.py) uses the existing native
freeze scan at this point for owner moves 189 and 199. It stops on
unmodeled suppression. The old replay only sampled input on that tick.

| Throw | Unlink | Stop after unlink and next two ticks | First bubble hold | Release |
| --- | ---: | --- | ---: | ---: |
| Forward or back | 76 | 2, 1, 0 | 79 | 178 |
| Air | 72 | 2, 1, 0 | 75 | 198 |

The victim remains on record 20 during the countdown. Child 64 catches
the victim on record 45 one tick earlier than the original survey
reported. The release deadlines come from extended neutral inputs.
The ordinary 169-tick ground and 177-tick air comparisons end during
the hold. Windows traces `8614437c` and `f78d1730` each matched all 72
throw inputs across 12,360 ticks. The separate capture
and rollback checks on `f78d1730` covered 32 Umbrella streams including
Wishmaker, with 6,576 ticks and 3,048 held samples. They select the
expected timing from the saved report's reference dependencies so the
earlier bank remains testable.

## When the incoming script reads the current move

Two right-facing P1 mirrors isolate a different issue on Windows trace
`f78d1730`. Both defenders were in Stand (21) before contact. At the
incoming marker, the original actor's slot `0x27` already held s.Hit
(257). That entry contains the `Hitstun` category (`0x26DCC58C`). The
host read the defender's pre-contact move.

| Input | Tick | Native source | Native stop writes | Negative control | Final native reaction |
| --- | ---: | --- | --- | --- | --- |
| `annie.vs-annie.p1.s-pillarofcreation.super.r` | 74 | Child 15, record 6 | 9 then 50 | 9 then 9 | 326, record 1 |
| `blackdahlia.vs-blackdahlia.p1.c-hp.close.r` | 23 | Point move 124 | 20 | 20 then 12 | 271, record 1 |

To inspect the writes, watch victim offset `0xD0` at instruction
`0048C22B` during the dispatch of `defender.incoming` in
`_Trial.apply_frame`. The diagnostic control replaced only the incoming
category operand `[36, 652002700]` with `[36, 0x12345678]` in a temporary
copy of the script. Both control values reproduce the original host
discrepancy. Reaction records and velocities were unchanged. Black
Dahlia's separate `OTG` query (193454969) remained intact. This control
does not test earlier contact predicates, block, armor or a downed target.

## Remaining contacts on Windows trace `ea6ca946`

The W29 comparison uses the same original banks for these inputs. The
counts below include both player assignments and directions. An unsupported
rejection here means its required positive control failed. An unreached
cancel means the follow-up did not produce the requested hit.

| Selected inputs | Matched | Different | Unsupported | Unreached | Checked ticks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Annie, Pillar of Creation including meter controls | 12 | 8 | 4 | 0 | 7,608 |
| Squigly, flame super including meter controls | 18 | 4 | 2 | 0 | 7,608 |
| Robo-Fortune, j.HP, j.MP into j.HP and c.MK into c.HK | 28 | 4 | 0 | 8 | 5,184 |

### Annie's left-facing Pillar of Creation

The original and W29 agree on the 50-tick stop value at first impact. In the
left-facing casts the only observed difference is the victim's facing
from ticks 74 through 144, inclusive. Both the mirror and Filia show
the same difference. The input direction describes player one, so
Annie faces left in the P1 left and P2 right setups.

Child 15 record 4 saves whether its original facing was negative in
slot `AE` and forces its own facing to +1. In a fresh left-facing mirror
replay, the first and second hits at 74 and 119 initially set the
victim's slot `38` to -1 in entries 257 and 259. The incoming scripts
read `81:AE` and change it to +1. The actor's local X velocities after
the turn are -2 and -3. The right-facing control leaves `AE` zero and
the victim facing -1 with the same local speeds. W29 retained the
initial victim facing while its world velocities already agreed.

### Squigly's eighth flame contact

In `squigly.vs-squigly.p1.s-flameball.super.r`, the original accepts
hits at 155, 163, 173, 181, 191, 200, 209 and 219. W29 accepts the last
hit at 218. The native victim at 218 has 11,522 life, move 315, pose
765, zero stop and X speed -9. The host has 11,176 life, move 314,
pose 764, seven stop ticks and X speed -12. The mirrored left-facing
control actually hits at 218 on both sides of the comparison.

The original actor probe ran `0049E350` on the live attack and hurt
rectangles immediately before `0049E470`. Child 76 faces left and has
scale 0.75 on both axes. Heights below are relative to the stage floor.

| Tick | Flame pose | Flame X | Flame height | Target X | Attack left edge | Hurt right edge | Result |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 218 | 1653 | 2303.42993 | 292.57336 | 2125.5 | 2183 | 2182 | One unit apart |
| 219 | 1654 | 2281.89893 | 305.27835 | 2116.5 | 2161 | 2163 | Two units of overlap |

The nearest pair at 218 touches vertically at world Y 308. At 219 the
successful pair uses a different hurt rectangle. The first steering
divergence is earlier, on tick 163. The target's X before its own
motion is 2280, while the new X is 2268. The flame reads operand
`11:A0`. The original copies world X from actor offset `0x2F4` to
slot `A0` at `004981E8..004981F8`. The movement update at `0049CD85`
writes back to `0x2F4` and leaves `A0` unchanged.

Changing only the X that the flame reads to the target's post-motion
coordinate reproduced the host path in the original. On tick 218 the
flame reaches (2302.77246, 291.48590) at the same scale. The attack's
left edge then touches the target at 2182 and hit eight occurs one
tick early. The ordinary inclusive overlap rule accounts for both
results. The steering input and collision positions need distinct
sampling times.

### Robo-Fortune's air follow-up at the floor

The mirror air reactions now display 250 on impact. All four mirror
j.MP into j.HP cancels agree through the fourth hit. Both versions also
show a single hit at tick 17 in the c.MK into c.HK setups. Move 123
writes response 14 and the mirror displays Hit_Tripped (293). No c.HK
hit follows, so all eight cancel outcomes remain unreached.

Against Filia, j.MP connects at 24, 28 and 32. At tick 54 child 28 hits
Filia as she lands. A native probe immediately before the descriptor
selection at `0049F165` found support 1 and height 0, with actor slots
`3E = 1`, `05 = 0`, and `9F = -33`. The air script starts j.Hit (205)
and displays 229, pose 729, with horizontal speed magnitude 6 and
upward speed 8. W29 displays 213, pose 702, with horizontal speed
magnitude 14 and vertical speed -33. In the mirror the target landed
two ticks earlier. Its slots are 2, 1 and 0 respectively and the
ground script starts s.Hit (224) before displaying 234. The difference
is specific to a contact before the next floor scan.

### Isolated follow-up to W29

An isolated Windows build with `/O1` used the same inputs, original
traces, outcome checks and rollback comparisons. The first candidate
(`4eb3bf80`) carried through the projectile's scripted facing change
with a local velocity remap. It also read Filia's prior air stance on
the first landing tick for projectiles. All 24 Pillar inputs passed,
including the four requalified meter controls. All four j.MP into j.HP
cases against Filia passed. Squigly's traces were identical to W29.

A second candidate (`229e5ace`) also supplied the opponent's pre-motion X
to child 76. It reproduced the original flame coordinates above and
hit at 219 in the right-facing mirror. All 24 flame inputs passed.
Twelve earlier passing controls changed only in their internal state
checksums as the flame followed the corrected path. They reproduced
the same checksums on rollback. The other 60 controls retained the
entire W29 host trace, including the checksums.

Across the three groups the second candidate matched 80 of 88 inputs
and checked all 20,400 ticks, with zero frame differences, unsupported
cases or rollback discrepancies. The eight c.MK into c.HK outcomes
remained unreached. These are focused probe results for the changes
selected for W30. The W29 table above retains its original counts.

## Reproduction

Use the local original executable, game data and native module paths
described in the [reference setup](roster-reference.md). The last two
commands require the indicated report bank and its matching host.

```powershell
python -B tests/roster_weight_facing_test.py
python -B tests/roster_laser_tags_test.py
python -B tests/roster_release_stop_test.py
python -B tests/roster_spawn_captures_test.py --reports build/roster-full28 --character umbrella
python -B tests/roster_helper_trace_test.py --reports build/roster-full28 --character umbrella --binary build/roster-w28/filia-trace.exe --out build/umbrella-helper-check.json
```
