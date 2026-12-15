# Striking children in paired point replays

[The shot adapter](../scripts/roster_spawn_shots.py) routes specific
combinations of point move and child number through the
[shared x86 scene](../scripts/roster_spawn_scene.py). The input stream
specifies both points from tick zero. The reference uses the installed
tables, original executable, scripted actor clocks and geometry. No host
coordinates, contact times or outcomes enter the reference.

## Scope

The table counts previously stopped inputs in `build/roster-full24`.
The 592 requests span 148,032 input frames. A request identifies work
for the reference engine and carries no presumption of agreement.

| Point | Initiating move → child | W24 stops eligible for replay |
| --- | --- | ---: |
| Fukua | 161, 165, 172, 176 → 2. 179 → 6. 144–146 → 10. | 240 |
| Double | 156, 158, 160 → 51 | 96 |
| Valentine | 175, 181 → 34. 214 → 39. 215 → 40. | 120 |
| Painwheel | 182 → 26. 183 → 27. 184 → 28. | 48 |
| Squigly | 285 → 66. 180 → 51. | 88 |

The paired worker installs `runner.configure`, `runner.extensions.configure`
and `runner.spawns.configure` in that order. The spawn registry installs
the scene before the shot adapter. A stopped input qualifies only if
its character, child and originating move match. For example, a
Squigly post-contact request for child 89 stays with its own handler.
The adapter leaves unrelated actors in the shared queue.

## Native order and contact limits

* Creation at `0049A5CE` copies the mask from the immediate spawner.
  The branch at `0049A60D` tests slot `3A`. If set, the child enters
  the record dispatcher via `0049A62B` and `00498E88` before any
  ordinary command scan. The first record can install a descriptor
  before an immediate link at `0049B927` selects the flight animation.
  This distinction affects Double's medium Luger and Valentine's item.
  A zero slot defers the first record. The ground scalpel control
  creates eight children on tick 55 with record −1.
* A caster's own flash bit is excluded from the mask published at
  `0058C92E`. Fukua's child 6 enters on tick 38 during the flash that
  began on tick 35. It inherits zero suppression and is eligible to
  update under `00589771`. A shot with inherited suppression, a new
  flash during flight, or an eligible attack while masked stops the
  fixture. Opposing child attacks also stop it.
* `0049A69E` follows spawn requests in order. `005A84C0` assigns an
  increasing actor ID. `0058DDA1` sorts the candidate list with the
  comparison at `0058A150`. The native loop at `0058E260` leaves the
  scan on the first success for a recipient at `0058E29C`. The shared
  scene preserves this order within each collision mode and checks
  mode 1 before mode 2. Contact uses the installed attack and hurt
  rectangles and the x86 descriptor evaluator at `0049E470`.
* Captures follow the [measured helper routes](../scripts/roster_spawn_captures.py).
  They require the selected native transition and a valid target
  record. Unsupported links and inputs terminate the measured prefix.

## Five controls against the W24 host

The [regression](../tests/roster_spawn_shots_test.py) runs each control
in a mirror and against Filia, from both player slots and both facings.
The masks below assume right-facing P1 with an idle opponent. Begin
with four neutral samples and 500 meter per point. After the command,
append 155 neutral samples for a special or 310 for Squigly's super.
All tick indices start at zero.

| Control | Masks | Gap | Birth | Mirror hit ticks | Filia hit ticks | Final victim life |
| --- | --- | ---: | ---: | --- | --- | ---: |
| Fukua standing medium fireball | 4, 6, 34 | 780 | 18 | 33 | 33 | 14,900 |
| Double medium Luger | 1, 5, 4, 6, 34 | 780 | 20 | 33 | 33 | 14,850 |
| Valentine standing medium item toss | 4, 6, 34 | 780 | 23 | 40 | 41 | 15,200 |
| Painwheel medium Nail Punch | 4, 6, 34 | 780 | 35 | 56 | 58 | 15,150 |
| Squigly Opera, light and medium | 4, 5, 385 | 450 | 63 | 74, 87, 100, 113, 126 | 74, 87, 100, 113, 126 | 13,760 |

All 40 point traces matched the W24 host `643de77a` across 7,736
frames and 72 damaging contacts. The reverse-order restored replay
had zero differences. All five regression tests passed using the
instruction-counted x86 backend. The first four controls overlap
the roster survey. Opera uses a deliberate gap of 450 to obtain five
actual impacts. At the survey gap of 780 the same command can miss.
Keep this focused result separate from roster totals. The child
samples establish which records and hit events the reference ran.
The point comparison does not establish complete child visual or
trajectory equality.

Run from the repository root. Omitting `--host` runs the original
checks alone. Providing the host also compares the 40 controls to
the ordinary and reverse-order restored simulations.

```powershell
python -B tests/roster_spawn_shots_test.py --dump build/roster-w24/skullgirls-foit-dump.exe --host build/roster-w24/filia-trace.exe -v
```

## Separate W24 disagreements

These P1 right-facing examples use an idle Filia at gap 780. They
remain outside the five matching controls.

* For Fukua's air fireballs the first vertical motion difference is
  on tick 14, before the child appears on tick 25. The original reports
  height 178.5 and speed 7.5, the host 186.75 and 15.75.
* For the standing super fireball the original contacts on ticks 59,
  65, 71 and 77. The host reports 59, 65, 66 and 67. At the first
  contact the original has already selected Filia move 290, record
  0 with three ticks left. The host's reaction cursor is absent.
* For `s-blackpol.super` the original child contacts on tick 109
  and the host on tick 115. The point follow-up lands on tick 169
  in both. The medium shadow clone reaches its native capture on tick
  54 and deals 750 damage on tick 80. The host misses this capture.
* Valentine's ground scalpels damage the original defender once per
  tick from 78 through 85. The host groups the eight contacts on ticks
  80, 81 and 82. The separate original regression checks the recipient's
  final life of 12,619.
