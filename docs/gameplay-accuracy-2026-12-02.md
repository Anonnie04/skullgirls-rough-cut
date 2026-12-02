# Character gameplay accuracy: native defaults

The first shared gameplay fix restores per-character defaults from the original
FOIT data instead of using the generic Cerebella fallback for every fighter.
This addresses script resets of gravity, movement parameters, render scale and
other authored variables. It does not enable the currently disabled specials.

## Original-game evidence

`FUN_004927d0` reads the entity name, optional palette metadata, five-byte
records and the 177-float default block. The reconstruction previously retained
that block for child effects only; root fighter tables remained zero-filled.
The parser now walks the palette metadata (`FUN_004852d0` / `FUN_0048b050`) and
retains the root block too. The end of this metadata must match the independently
decoded sprite-table boundary; truncated or inconsistent metadata is rejected.

The machine code at `00491950` reads slot N from the current entity's default
definition at `+0x2e8`. Opcode 8 reaches this helper through `0048c0d0`.
`FUN_0049cdf0` also restores gravity and friction from that definition on a
move change. A shared Cerebella constant block is therefore not equivalent.

## Runtime changes

All 17 adapters based on `CerebellaPlayback` bind their own root defaults before
the first animation record. Script reset operations and shared move changes
use those values. Binding runs once, preserving live modifications thereafter;
copies for rollback or teams retain a shared immutable default block. Keeping
this data out of the inline playback struct avoids increasing snapshot stack
usage across all optional character adapters.
Unknown host variables remain opt-in rather than being enabled by this change.

Filia's blockbuster playback and Valentine's reaction playback also retain
the defaults supplied by their existing `initialize(table)` call instead of
overwriting them with manually assembled or Cerebella values.

## Regression coverage

`character-defaults-test` failed before the fix and now checks 1,685 actual root
reset expressions from all 17 shared adapters. It explicitly enables each tested
destination to test the reset operation independently of unsupported host state.
It also checks root data alignment against known health/friction/scale values,
gravity/friction restoration through base dispatch after copying playback, and
preservation of live state when binding is called again.

The existing Beowulf movement test exposed a concrete gameplay difference:
`Jump_Start_N/F/B` restores slot `0x7c` from his root definition, which is zero.
The previous fallback supplied Cerebella's value of one, granting Beowulf an
extra air jump. The test now verifies the zero budget and compares a second
up input with a copied neutral-input trajectory, in both facings. Both must
follow the same jump arc and return to idle.

Final validation: the full Windows Release build succeeded and all 37 CTest
cases passed (83.02 seconds, two tests at a time), including all character
suites, local Versus, story, controller and rollback checks. The normal build
step updated the portable executable. Linux and full frame-by-frame native
equivalence have not been tested.

## Next gameplay targets

The existing move suites establish useful smoke coverage, not frame-by-frame
parity. The next work should trace one mechanic at a time against native code
and authored move data, then test both players and facings, interruption,
resource consumption, team transitions and rollback:

- Big Band parry interception and its input windows.
- Disabled capture sequences: Squigly, Fukua, Double, Annie and Valentine.
- Character resource and object interactions, including Marie and Umbrella.
- Shared hit/block reactions, damage scaling and team/assist behavior.

These items remain open; the native-default fix is one completed part of the
character accuracy work, not a claim of complete character parity.
