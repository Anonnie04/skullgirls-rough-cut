# Spawned attacks after Preview 9

The [audit](roster-spawn-repairs.md) compares the same 19,544 inputs across builds. It keeps 1,332 first differences from Preview 9 as a separate group. The [replay guide](roster-comparison.md) describes the full run. Each input uses a mirror or Filia, with both player assignments and both physical facings.

## Parasoul

[The dedicated regression](../tests/roster_parasoul_spawn_test.py) checks 56 cases, 16,232 frames and 1,016 contacts. The larger child selection has another 96 prior passes. All 152 complete through the last frame in normal and restored play.

| Family | Cases | Original observation | Engine change |
| --- | ---: | --- | --- |
| Silent Scope | 16 | The bullet starts at tick 56 and hits at 86. The victim pauses for 25 ticks. | The caster can emit a live child while the screen is frozen. The victim script writes its recovery selection back to the bullet. |
| Crimson Hunting | 16 | The first contact occurs at 62 in the mirror and 63 against Filia. Both finish at 139, with 60 or 58 hits. | Each recipient accepts the first successful projectile contact in the scan. Other overlapping bullets stay available for subsequent ticks. |
| Soldier Call Point | 16 | Capture and release inflict separate damage. The victim finishes at 15,000 life. | A new soldier waits for the normal scan when slot 3A is zero. The capture transition runs on contact and the victim follows its selected throw record through release. |
| Rapid light shots | 8 | Ticks 176, 187 and 188 each have one hit. | The [tear-chain reference](roster-tear-chain.md) now measures both ignitions. The host applies the same per-recipient limit as for Crimson Hunting. |

## Shared mechanisms

- An incoming script can change the attacker's pause through the last-contact relation. Fukua's super fireball hits at 59, 65, 71 and 77. The defender can enter a new reaction during the previous pause, so the trace samples that record even when the ordinary animation clock is frozen.
- A launch with positive vertical velocity may still use the standing hit entry. The incoming movement mode selects the entry before the first upward step. When the victim lands against the camera boundary, the horizontal limit is applied before clipping the diagonal displacement to the floor.
- A hit increments the contact counters. A local script flag changes only when an authored expression writes it. The distinction matters for multi-hit children that inspect their own flags before leaving a loop.
- A point can move after emitting a child in the same update. The emitter's position before that movement determines the starting location of Valentine's scalpels, Big Band's podium and Black Dahlia's shots. Repeated descendants can read writes from the preceding spawn.
- A normal or special can earn enough meter on an immediate startup marker to enable a second command scan. If the original accepts a move in a rejection test, the audit records a missed outcome even when every frame agrees.

The [impact regression](../tests/roster_spawn_impacts_test.py) checks the hit counts, first and last impact, repeated contact intervals and final life for eleven families. The four left-facing Robo-Fortune lasers take a distinct branch in the original. Their timings are checked, but the requested move remains unverified. See the [Superlaser controls](roster-superlaser-controls.md). The [capture regression](../tests/roster_helper_trace_test.py) replays attached victims against the saved original, including a second run with state restoration. The [audit rules](roster-spawn-regression.md) pin the historical observations separately from the corrections to the original replay.

## Wall impacts and the persistent head

[Ms. Fortune’s head](roster-headsplosion.md) must already exist when the super begins. Introducing it in the setup changes the original handoff time. The audit keeps those sixteen differences open.

[Marie’s air throw](roster-spawn-regression.md#air-throw) requires the victim’s wall correction on the following update. The original writes the freeze before the immediate transition out of the wall impact record. The host now publishes the new pause and holds the victim still while the timer counts down.

## Reading the numbers

A match requires the complete original timeline, a successful intended action and a deterministic replay. The overall combat pass rate divides matched inputs by the 19,544 generated inputs for the 17 partial fighters. The repair rate divides new passes from the original 1,332 differences by 1,332. Each is a test result. A first pass also requires the character-specific inventory, resource and team mechanics, intro coverage and the Windows regression checks in the [parity ledger](../CHARACTER_PARITY.md).
