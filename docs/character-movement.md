# Character movement audit

Source: the local original Windows `SkullGirls.exe` (SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`)
and each character's decoded FOIT definition in `characters-foits.gfs`.
Values below are the original initial slots, before move scripts change them.
Decimals abbreviate binary32 gravity values; code reads the original float bits.

| Character | Gravity (36) | Extra jumps (7c) | Air dashes (7d) | Takeoff lockout (80) |
|---|---:|---:|---:|---:|
| Filia | 1.5 | 0 | 1 | 5 |
| Cerebella | 1.66666675 | 1 | 0 | 2 |
| Peacock | 1.5 | 1 | 1 | 8 |
| Parasoul | 1.66666675 | 0 | 0 | 10 |
| Ms. Fortune | 1.5 | 1 | 1 | 6 |
| Painwheel | 1.5 | 0 | 0 | 0 |
| Valentine | 1.5 | 1 | 1 | 8 |
| Squigly | 1.5 | 1 | 0 | 5 |
| Fukua | 1.5 | 1 | 0 | 5 |
| Double | 1.83333325 | 1 | 0 | 8 |
| Big Band | 1.83333325 | 1 | 0 | 6 |
| Eliza | 1.66666675 | 0 | 1 | 8 |
| Beowulf | 1.66666675 | 0 | 0 | 0 |
| Annie | 1.5 | 0 | 1 | 8 |
| Umbrella | 1.5 | 1 | 1 | 4 |
| Marie | 1.5 | 1 | 1 | 8 |
| Black Dahlia | 1.66666675 | 1 | 1 | 8 |
| Robo-Fortune | 1.66666675 | 1 | 1 | 8 |

All 18 definitions start with friction (37) = 1.5, timer 81 = 15 and timer
82 = 0. These slots are live: move scripts can reset, decrement or replace
them. Air-action counts in this table are initial budgets, not grants of
additional actions after every move transition.
Some are unused generic slots: Marie and Umbrella have no air-dash move links,
Umbrella and Black Dahlia have no ordinary double-jump entry, and Robo-Fortune's air dash additionally
requires runtime bit 29. The native links decide availability.
Black Dahlia's dash input selects her own command hop. Eliza's jump records
explicitly restore gravity from her default slot 52 (1.5), rather than
slot 36 (1.66666675). The airborne hitstun records have a conditional 1.5
gravity override for reaction 18; ordinary hitstun retains character gravity.

The common native constructor (`FUN_00491bc0`) copies the entity's own initial
float table. Move entry (`FUN_0049cdf0`) restores gravity and friction from
that same definition. The adapters now bind their movement slots before host
input processing, retain their own defaults on subsequent move entries, and
use live gravity/friction in ordinary hurt and falling paths, evaluating
reaction records before physics. Filia's ordinary air hitstun now uses her
1.5 gravity instead of a hardcoded 1.0. Hit-script default queries
(opcode 8) also use the defender's definition.

The 17 FOIT-driven fighter adapters evaluate locomotion with the shared native
record evaluator: move script first, active record next on every tick, with
the original entry-only and temporary-state flags. Conditional variants and
directional successors read the character's own table. Ground jumps now retain
the original entry links, including their direction-latch reset, instead of
skipping directly to an inner takeoff animation. Floor clipping preserves the
downward velocity required by the original landing links; the authored landing
record clears velocity. See [jump-landings.md](jump-landings.md).
The host still selects combat commands and applies stage/floor limits. Filia retains her existing
manual movement adapter; her original `RunFwd` speed is 13, and `RunFwd_Stop`
inherits the incoming velocity and applies friction. Her old loop used 14 and
her stop kept that fixed speed.

`movement-data-test` reads all 18 original definitions and checks default
bindings. Its fixtures exercise move/record ordering, continued records,
entry-only records, self loops and modified character defaults through all 17
FOIT adapters. It also checks Filia's walk and run constants against her table.
The fixtures preserve host-set freeze and presentation mode until an authored
script changes them. `movement-moves-test` exercises all 18 characters in both
facings through the gameplay host: authored walking, jump/hurt gravity,
reaction-18 overrides, air-action restrictions, floor return, launch defaults,
Filia's running stop and deterministic snapshot replay. It also checks consecutive
forward/backward/neutral jumps and all six air-normal exits in both facings for
every character, keeping the same actor between consecutive jumps.

The shared evaluator exposes accurate idle categories. This revealed a stale
context in existing throw callbacks: related-entity queries were reading the
idle adapter while its independent native throw-exit timeline was active.
Those queries now use the active reaction's categories and stun clock.
`capture-moves-test` checks the handoff; Eliza's original super hit/damage tests
pass without changing their target positions or assertions.

`scripts/compare-movement.py` executes original x86 instructions
0x0049ba6c..0x0049bb7d with Unicorn, then compares raw float bits with the C++
integrator. The 25,920 cases cover the 18 source profiles, modes 0..4, both
facings, positive/negative/zero velocities and modified gravity/friction,
including negative friction: zero mismatches. The harness starts after move
scripts and stops before capture/collision handling. It does not prove full
input timing, floor/stage clipping or whole-match parity.

Reproduce against locally supplied original assets:

```powershell
build/Release/movement-data-test.exe runtime/data02
build/Release/movement-moves-test.exe runtime/data02
python scripts/compare-movement.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/Release/movement-data-test.exe --data runtime/data02 --module-dir output/native-compare-deps --report output/movement-audit/native-physics.json
```

The native harness requires `pefile` and `unicorn`. Original executable and
asset dumps are local evidence and are not included in the repository.

Final validation: Windows Release build and all 48 CTest checks passed;
the runtime preview matches the built executable. Packaging was deferred.
