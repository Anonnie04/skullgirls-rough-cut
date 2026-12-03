# Ms. Fortune mismatch audit (2026-12-03)

Confirmed and fixed: `Menu::tick_msfortune` applied the inherited Cerebella
constant (1.666666746...) to airborne hit/block reactions. Ms. Fortune's root
FOIT default at slot 0x36 is 1.5. Her ordinary movement already uses the live
slot through `CerebellaPlayback::integrate`, so the reaction path could produce
a different fall arc for the same velocity.

Native evidence: the local executable export's `FUN_0049a7f0` adds vertical
velocity to position and subtracts entity slot 0x36 from vertical velocity for
movement modes 1 and 2. `FUN_0049cdf0` restores authored gravity on move changes.
The fix reads `actor.value(0x36)` rather than inserting another hardcoded value.

The new regression failed before the fix and passed afterwards. It checks a
450-unit starting height and velocity 10: the next position is 460 and velocity
8.5, for both facings and both airborne hitstun/blockstun. It also verifies
hit-stop freezes this motion and restoring the fighter reproduces the result.

The Ms. Fortune suite additionally passed its existing command, head-detach,
recall, head-hit damage, throws, team transitions and save/restore checks.
These are smoke/regression checks, not exhaustive frame-by-frame native parity.
The head recall path still contains host-authored timing, pickup-distance and
landing checks; their complete equivalence was not established by this audit.

Validation: rebuilt the Windows Release Ms. Fortune test and playable executable;
Ms. Fortune, character-defaults and FOIT script suites all passed (8.09 seconds).
The runtime executable was updated. The entire 37-test suite was not rerun for
this one-line character-specific change. Earlier unpublished gameplay changes
were preserved; no new GitHub release was published.

## Owner-category checks

The follow-up comparison found that the persistent-head condition adapter
deleted owner category tests (0x20/0x21, entity flags 9, slot 0x27).
Those authored restrictions are now evaluated through the normal related-entity
binder, including conditions in rejection steps. A focused regression reproduces
the former bypass: a forbidden owner category previously accepted the condition.

Ms. Fortune now binds the current move's categories before body link evaluation
and before the first record of an immediate successor. Untagged moves replace
the old list with an empty list. The head's owner context also derives categories
from the current move, covering landing/reaction changes made after animation.

Regressions cover positive and negative head category tests, unavailable owner
context, rejection steps, immediate successor scripts and owner snapshots after
an external move change. Existing head detach, attacks, recall, interruption,
damage, tag/assist and save/restore checks remain enabled. The custom Cat Call
pickup/cancellation logic is still not claimed to be an exact native port.

Follow-up validation: full Windows Release build succeeded and all 37 CTest
cases passed (132.88 seconds, two at a time). The build updated the portable
runtime executable; its SHA-256 matches the Release executable. Linux and
frame-by-frame original-game parity were not tested.

## Head visibility, physics and authored recall

The next pass reproduced a visible defect that the earlier smoke tests missed:
the head's Attached move writes slot 0xa4 to zero, but the legacy persistent-child
move-change path did not restore the authored render scale on detachment.
The new scale regression failed before the fix. Detached-head fixtures now also
paint the actual effect and require nontransparent pixels in both facings.

The persistent head now uses the existing native-derived combat entity evaluator
throughout its gameplay lifecycle. This executes live records, conditional
variants, authored scripts, timers, movement and attachment evaluation rather
than the older one-shot visual-effect interpreter. Ms. Fortune children also
enable the named-point attachment path used during authored presentation.

Native references checked in the matching local executable export:

- `FUN_0049cdf0`: restore scale, texture defaults, gravity/friction and transient
  move state on move entries, including self loops. The persistent head now
  receives these resets instead of retaining the hidden Attached scale.
- `FUN_0049a7f0`: movement modes 1/2 apply gravity, 1/3 apply horizontal friction,
  and mode 4 suppresses integration. Regressions check displacement and velocity
  in both facings and after snapshot restoration.
- `FUN_0049c4c0` and `FUN_004971f0`: named-point attachment and its integer
  transform. The attachment path shares the checked named-point helper, including
  the native exact-one facing test. Earlier code comments naming `0049c4a0`
  were inaccurate; the exported function starts at `0049c4c0`.

The adapter no longer forces head pickup at a hardcoded distance or synthesizes
the owner's recall flag from body move/record numbers. Head moves 29/30 now
consume the shipped owner handshake and proximity conditions. The body no longer
forces cancellation directly on button release; its authored links to move 162
evaluate the native loop variable and input conditions. The direct-entry recall
test now holds LP through the public key path, as the command requires, rather
than expecting an unheld call to complete automatically.

This is a source-level port of the relevant behavior into existing host data
structures, not verbatim insertion of Ghidra pseudocode or a claim that every
original head collision/callback has been reconstructed. Live-controller and
frame-by-frame original-game equivalence remain outside these regressions.

Validation for this port: full Windows Release build succeeded and all 37 CTest
cases passed (139.03 seconds). The earlier disappearing-head regression failed
before the move-reset fix and passed afterwards. Actual detached-head PNGs in
both facings were generated under the test working directory's
`build/msfortune-head/preview`; the right-facing fixture was visually inspected.
The portable executable was updated by the build and matches the Release
executable by SHA-256. Existing unrelated edits were preserved.
