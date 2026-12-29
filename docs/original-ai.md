# Original CPU opponents

Story encounters and Training CPU difficulty now execute the Lua routines in the
installed game's `core.gfs`. The neutral story stub and the interval-based
training opponent have been removed. `ArcadeMode/Random.lua` selects each of the
18 character modules and uses the original `LuaLib`, `Standard` and `AttackLib`
coroutines for decisions, attacks, defense, assists and tags.

The scripts remain game assets, loaded through the archive reader at runtime.
They are not copied into the repository or release. User-authorized local fixes
in `src/original_ai_patches.hpp` apply to exact source snippets at load time;
the installed archives are unchanged. Lua 5.1.5 is statically linked on Windows
and Linux; its license accompanies packaged builds.

## Recovered engine interface

`src/original_ai.cpp` implements callbacks, archive-only module loading, live
character handles, sprite variables/defaults/flags, category and assist tags,
children, hit references, dimensions, floor height, motions, recorded sequences
and input output. The original six-character ordering is opponent point and
reserves in slots 0–2, CPU point and reserves in 3–5. Handles follow stable team
member IDs across tags, with reserve order following the current team order.
Multiple arguments to `hasTag` must all match. Dynamic categories, retained
reserve actor state and writes, and the distinct AssistOK/PointAssistLock values
are exposed directly. Hit references identify active descriptors even on a
whiff; contact counts do not replace descriptor identity.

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
| `005360a0` | Last contact reference, independent of the current hurt state |
| `0053a2c0`, `0053a350`, `0053a7c0` | Mutable next queued input, button aliases/states, and relative direction |

Training retains manual-control and recording/playback priority. Local versus
and network games continue to use human input. Pausing stops CPU updates.
Combat snapshots preserve Lua heap addresses and contents, suspended coroutines,
garbage collection state, input queues and stable queued-input handles; resuming
does not restart the current routine. AI and gameplay consume the same native
LCG stream, which the match snapshot restores. Snapshot data is process-local
and tied to its controller.

## Local original-script repairs

The patch layer fixes shared weighted-choice handling, missing local context,
incorrect helper names, optional arguments and difficulty-zero tables. Callable
pools with no eligible action yield before returning; string, boolean and table
selectors remain strict. False remains a valid weighted result. Delayed actions
retain explicit arguments or the arguments supplied with the weighted option.
These repairs intentionally change faulty original script behavior.

Peacock's installed script refers to unwritten air-combo and ground-chain
functions. Local repairs reuse its existing forward-jump HK and light-chain
actions. These are local policy choices, not newly recovered retail routines.
Asset-backed tests require every patch family to match the supplied source.

Implementation accounting for this bot pass is **three new API entries**
(`getNextInput`, `ZInput.button`, `ZInput.direction`), **four existing API paths
repaired or verified against native execution**, **18 reused character decision
modules**, and **30 local script-patch families**. The current resumption adds
five script-patch families and corrects one test fixture; it adds no engine API
implementations. These counts do not add move-destination implementation credit.
The [shared repair report](ai-script-repairs.md) records each new repair and its
original-function evidence separately from existing code verified.

## Validation and remaining limits

The [accepted current build](ai-completion-handoff.md) passes **164/164 CTests**,
**216/216 full bot fights**, **224/224 original API cases**, and the five corrected
Story startup fixtures against the original function (**14 fighter slots, zero
differences**). The bot matrix covers 1,643,077 gameplay ticks and 19,440 checked
rollback replay ticks. Exact binaries, source hashes, and receipts are recorded
in [the machine checkpoint](checkpoints/ai-completion.json).

`original-ai-test` checks motions in both facings, held/released buttons,
instruction limits, missing modules and deterministic coroutine/GC snapshots.
Its asset-backed mode runs all 18 original character scripts for 1,800 frames
each. `cpu-moves-test` covers live Training input, movement, attacks, contact,
manual priority and snapshot replay. Story tests check regular encounters.

`scripts/original_ai_contract.py` executes seven original functions for 224
cases, including descriptor metadata, last-contact ownership, root-owned child
filtering, RNG arithmetic, and queued-input mutation. Its hooks replace Lua
allocation/argument plumbing, not the engine decisions being checked.

`cpu-roster-test` uses both original-script bots in the actual match host. Its
default CTest covers 18 smoke fights; `--full` runs 216 fights across six
difficulties and both initial orientations, with mixed opponents and three-member
teams at Hard and above. Each fight must reach a knockout or the original round
timeout, produce attack inputs outside Sleepwalk, avoid script diagnostics and
non-finite state, and reproduce inputs/gameplay checksums after rollback.
The current acceptance receipt is recorded separately in the
[CPU implementation handoff](ai-completion-handoff.md).

This ports the original decision scripts and the engine interface they use; it
does not establish frame-for-frame retail match parity. Accuracy also depends
on the recomp's fighter, collision and projectile adapters. Authored effect
children and Filia's separate Ringlet/Trichobezoar adapters are exposed; this
does not certify every unconsumed entity field or full retail child-graph parity.
BossMarie combat remains a preview checkpoint. The
unused predictive/debug simulation and tutorial scripting interfaces are outside
this CPU-opponent path. Recoverable errors in original routines are logged in
the controller diagnostic and retain the scripts' normal coroutine recovery.
