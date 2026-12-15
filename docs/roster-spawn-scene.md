# Spawned actors in paired practice

The W24 reference stopped on 2,872 of 19,544 input streams when an actor
entered the scene. In 312 of these the Windows trace already differed from
the original. [The cohort audit](roster-spawn-results.md) follows each of the
2,872 inputs through the next measurement. [The full comparison](roster-spawn-extensions.md)
also checks the other streams on the same Windows executable.

## What runs

The original executable and character archive stay read-only. Both the
accelerated and instruction-counted workers install
[the same handlers](../scripts/roster_spawn_stage.py) after the existing
paired reference. The replay uses the exported action definitions and the
installed x86 routines. It never reads the host's answer.

- [The actor list](../scripts/roster_spawn_scene.py) gives each actor separate
  state, an animation clock, a descriptor latch, and links to the point,
  immediate carrier, opponent and last contact. The command history belongs
  to the point. The child uses its own definitions and the point's sprite
  library. Effects can emit other actors during the same update.
- The mask copy at `0049A5CE` precedes the birth test at `0049A60D`. On
  an immediate entry the first record starts without an input scan.
  A deferred entry uses the normal transition scan on the following tick.
  This distinction matters when an initial record is already actionable.
- Random children share the paired scene's stream. If a point drew before
  a random actor appeared, replay restarts from the paired seed. Every
  previously returned observation must agree before the replay can
  continue. The choice is independent of the desired action and result.
  On Marie's heavy Gigan Punch and Gigan Laser releases the new seed
  selects a conditional standing heavy kick while the button is held.
  Move 117 requires nonempty, strictly separated attack and hurt
  rectangles before submitting its predicate to the native check.
  Two close controls at gaps 95 and 120 must stop before any unverified
  incoming effects.
  The 16 original release inputs now cover all 4,032 ticks. All eight
  heavy Gigan Punch releases match. Each of the eight heavy Gigan
  Laser releases first differs at tick 173 in the hit count and the
  victim's life, reaction and vertical velocity.
- [The shot routes](roster-spawn-shots.md) bind selected actions
  and emitters for Painwheel, Valentine, Double, Squigly and Fukua.
  [Contact effects](roster-spawn-contacts.md) include the Egret bullets,
  tear ignition, flame managers and Peacock's nested weight projectiles.
  An accepted native request at `004A1211` saves the world coordinates and
  recipient state. The worker enters that child after the current x86
  call returns, without nesting emulator calls.
- [Helper captures](roster-spawn-captures.md) keep a separate
  captor and point. The linked victim uses the selected throw record,
  current camera bounds and named sprite anchors. The replay checks both
  native links on entry and release. A moving Squigly carrier additionally
  propagates displacement through `0049C4C0` and `0049C7B0`. Extended
  neutral inputs used to inspect releases are separate from the inventory.

## Contact order

The original sorts sources by creation ID at `0058DDA7`. For each
recipient it scans ordinary attacks at `0058E260` and stops on the first
successful contact at `0058E29C`. The next pass skips served recipients
at `0058E36A`. The paired worker retains creation order within each pass,
including the older point's opportunity to connect. A rejected descriptor
leaves the recipient available. Other active bullets can be considered
on subsequent ticks, including during the victim's hitstop. The tests
cover Crimson Hunting and Sagan Beam, with a separate temporary protection
control.

Slots stay distinct after despawn to preserve pointers for surviving
descendants. The adapter stops at 384 allocated actors per side or 768
small definition tables per worker. Unrecognized callbacks, unsupported
links and opposing attack combinations can still stop a new input. The
existing simultaneous mirror checks have a separate reference path.

## Reproducing the checks

Use the [comparison commands](roster-comparison.md) to regenerate the reports.
The baseline Windows trace has SHA-256 prefix `643de77a`. All child stops
force a fresh original run from tick zero. Only a trace outside that set
can fall back to its old bank under the two pinned hook revisions.
For the subsequent Marie correction the runner accepts complete records
from the pinned first object run. It remeasures every interrupted child
input from reset, including all 16 releases.
The audit checks input identity, source hashes, cache selection, every
earlier observation, first differences and action evidence.

```powershell
python -B tests/roster_spawn_stage_test.py
python -B tests/roster_spawn_audit_test.py
python -B tests/roster_spawn_scene_test.py --dump build/roster-w24/skullgirls-foit-dump.exe
python -B tests/roster_multi_contact_test.py --dump build/roster-w24/skullgirls-foit-dump.exe
python -B tests/roster_spawn_contacts_test.py --dump build/roster-w24/skullgirls-foit-dump.exe
python -B tests/roster_spawn_shots_test.py --dump build/roster-w24/skullgirls-foit-dump.exe --host build/roster-w24/filia-trace.exe
python -B tests/roster_spawn_captures_test.py --reports build/roster-spawns
```

The main report measures the two point fighters. A match there can coexist
with an unmeasured object path or a rendering issue. The focused tests
inspect selected intermediate object states. Full trajectory agreement,
rendered attachments, other interactions and team situations require
additional evidence. Only mirrors and matches against Filia are included.
