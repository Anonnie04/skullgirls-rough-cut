# Native compound input slot (2026-12-03)

Completed the missing compound-button synthesis in `foit_input_sample`.
Native `FUN_0046c440` counts press/release/hold states in each three-button
group, requires LP and LK to share that state, and requires at least two
buttons in either group to share it. `FUN_0046c5b0` writes the result to input
offset 0x0f, which is `FoitInputSample::buttons[12]` after the three direction
bytes. This is LP+LK plus at least one of MP/HP/MK/HK.

The reconstruction previously left this slot at its default inactive value,
so command steps requiring it could never match. It now emits native values
0 (press), 1 (release), 3 (held), or 4 (inactive). Mixed press/hold/release
states do not count as a simultaneous chord. Slots 13 and 14 are unchanged.
No extra mutable state is introduced; copied input histories retain the
synthesized value for rollback.

The regression failed before implementation and passes after it. Coverage
exhausts all 4,096 combinations of four physical states over six buttons and
checks buffered commands in both facings, negative edges, held-edge rejection,
and restoration of an input-history snapshot. This implements the input slot;
it does not claim that every move or team mechanic consuming it is complete.

Validation: Windows Release build succeeded and all 37 CTest cases passed
(137.02 seconds, two tests at a time), including character moves, local Versus,
controllers, story and rollback. The local runtime executable was updated.
