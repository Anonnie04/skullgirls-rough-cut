# Original CPU opponents

Story encounters and Training CPU difficulty now execute the Lua routines in the
installed game's `core.gfs`. The neutral story stub and the interval-based
training opponent have been removed. `ArcadeMode/Random.lua` selects each of the
18 character modules and uses the original `LuaLib`, `Standard` and `AttackLib`
coroutines for decisions, attacks, defense, assists and tags.

The scripts remain game assets, loaded through the archive reader at runtime.
They are not copied into the repository or release. Lua 5.1.5 is statically
linked on Windows and Linux; its license accompanies packaged builds.

## Recovered engine interface

`src/original_ai.cpp` implements callbacks, archive-only module loading, live
character handles, sprite variables/defaults/flags, category and assist tags,
children, hit references, dimensions, floor height, motions, recorded sequences
and input output. The original six-character ordering is opponent point and
reserves in slots 0–2, CPU point and reserves in 3–5. Handles follow stable team
member IDs across tags. Multiple arguments to `hasTag` must all match.

Evidence is the local `output/SkullGirls.cpp` and installed executable:

| Original function | Behavior |
| --- | --- |
| `00531710` | Lua engine API registration |
| `00533030`, `00533120`, `00533180` | Character lookup, dimensions, floor |
| `005331c0` (native disassembly) | Sleepwalk=0, Easy=1, Normal=2, Hard=3, Ridiculous=4, Nightmare=5; fallback Hard |
| `00532d70` | Shared 32-bit LCG, 15-bit float samples and integer ranges |
| `00532ad0` (native disassembly) | Append an input sample to the queue |
| `00532260`, `0046e280` | Replace the current motion; comma steps and plus-button chords; tilde holds and caret releases |
| `00511ce0`, `00512090`, `005c1170`, `0046cd50` | Load/play version-1 recorded input sequences |
| `00535590`, `00535cf0`, `00535d90` | Sprite variable/default reads, equality and stable references |
| `00535df0`, `00535f30`, `00536140`, `00536790` | Tags, assist tags, children and hit descriptors |

Training retains manual-control and recording/playback priority. Local versus
and network games continue to use human input. Pausing stops CPU updates.
Combat snapshots preserve Lua heap addresses and contents, suspended coroutines,
garbage collection state, input queues and the CPU RNG; resuming does not restart
the current routine. Snapshot data is process-local and tied to its controller.

## Validation and remaining limits

`original-ai-test` checks motions in both facings, held/released buttons,
instruction limits, missing modules and deterministic coroutine/GC snapshots.
Its asset-backed mode runs all 18 original character scripts for 1,800 frames
each. `cpu-moves-test` covers live Training input, movement, attacks, contact,
manual priority and snapshot replay. Story tests check regular encounters.

This ports the original decision scripts and the engine interface they use; it
does not establish frame-for-frame retail match parity. Accuracy also depends
on the recomp's fighter, collision and projectile adapters. Authored effect
children are exposed; older separate projectile adapters do not yet all expose
the same child graph. BossMarie combat remains a preview checkpoint. The
unused predictive/debug simulation and tutorial scripting interfaces are outside
this CPU-opponent path. Recoverable errors in original routines are logged in
the controller diagnostic and retain the scripts' normal coroutine recovery.
