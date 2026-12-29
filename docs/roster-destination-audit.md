# Original-function pass over 1,644 destinations

The subsequent [implementation pass](roster-destination-implementation.md)
confirms 290 of these destinations and records the remaining 1,354 separately.
The pseudocode inventory and counts below describe the earlier audit.

The requested pseudocode fallback pass covers all **1,644** destinations that
lacked a positive displayed state in `build/roster-move-coverage62`. The pass also
ports the original dynamic move-category operations into the shared runtime.
Full legal-input acceptance of these destinations remains open. This count
measures coverage gaps; many states already execute through the existing table
interpreter.

Start with the [local destination index](../build/destination-audit/explained/index.md).
Each destination links its original engine functions, entry and record scripts,
ordered outgoing links, incoming source ordinals, exact conditions, variants,
hit callbacks, child definitions, root callbacks and remaining integration work.
The [machine-readable inventory](../build/destination-audit/explained/destinations.json)
retains hashes of each move and its pseudocode.

These destinations are authored states interpreted by shared native functions;
they are not 1,644 separate executable functions. The inventory preserves
**136,545 incoming input-reading links**, **17,753 distinct conditions counted
within each character**, and **23 shared original function bodies**. Conditions shared by
different characters are counted separately. Every destination is explicitly
`pseudocode_pending_live_integration`; none receives new full-acceptance credit.

## Implemented shared behavior

`FUN_0048c260` operations `0x76` and `0x77`, `FUN_0069dd30`, and
`FUN_0069dc70` establish a registry of dynamic category words keyed by actor
and move definition. The port implements unique insertion, duplicate rejection,
removal, and membership alongside the authored categories. Removing a dynamic
category cannot remove an authored category. Callback effects precede checking
whether the script result has a writable destination.

`FUN_0049cdf0` clears additions for the **incoming** move definition before
executing its scripts, including on self links. Character and effect move entry
now apply that reset. Snapshot copies own their dynamic vectors and the
deterministic gameplay hash includes the registry. Related-state queries through
the shared opponent/contact bindings use effective categories.

The native fixture executes the original insertion/removal/comparison dispatchers
and the registry-reset block at `0049ce13..0049ce7d`. Its preallocated map/vector
storage avoids replacing the original category algorithms. It covers two actors,
two definitions, authored/dynamic overlap, duplicate operations, raw identifier
words, self entry and returning to a move. The local C++ test also checks snapshot
isolation, hash restoration and side effects with an unwritable result slot.

The port is scoped to locally bound character state. Complete category queries
through every owner/captured/reserve relation, persistence when team actors are
reconstructed, and the full live handoff remain separate acceptance work.

## Explicit fallback cases

Black Dahlia's destinations 163 and 172–174 use assignment `0x2f` in
`FUN_0048c260`. It resolves the selected entity's side, traverses that side's
three original roster-order entries, looks up each live actor and queries
`FUN_0069dc70`. It returns one if any actor has the requested category, otherwise
zero. The current evaluator does not have the complete live roster registry
needed to reproduce this query. The per-destination pseudocode retains the query
and the original body instead of substituting a point-character-only result.

Black Dahlia 107 and Umbrella 253–254 use comparison `0x36` in `FUN_0048ce00`:

```text
resolve operands A and C; if either fails, return false
actor = resolve_entity(A); if absent, return false
value = actor.class_byte ? *(actor.definition_pointer_at_0x330 + 0x35c) : 0
return value == trunc(C)
```

That definition field is not exposed to the evaluator. Its semantic name is
unconfirmed; the report preserves the address and behavior without guessing it.
Other remaining work is chiefly legal route setup, incoming priority, contact
and capture timing, recovery/burst opportunities, children and team handoffs.
An existing interpreter or a matching prepared-state probe does not establish
all of those contexts.

## Reproduction and evidence

The executable and installed FOIT archive are pinned to:

- `SkullGirls.exe`: `c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`
- `characters-foits.gfs`: `2fd9bd524ca89732776575eea2d2ea6db16280a1404224d6e6c77cc65237bb20`

Generate the reports from the installed data and the existing decompilation:

```powershell
python scripts/roster_destination_audit.py --out build/destination-audit/explained
python -m unittest discover -s tests -p roster_destination_audit_test.py
```

The optional `--tables build/destination-audit/tables` reuses this pass's extracted
tables. The generator checks every queued incoming target and condition against
the frozen coverage, preserves duplicate ordinals, and requires exactly 1,644
unique character/target pairs. It records input, generator and original-function
hashes. The generated original-derived data stays in the ignored local build
directory; the generator, tests and this summary are tracked source.

After building the `foit-categories-test` target, compare it directly:

```powershell
python scripts/compare-foit-categories.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/roster-current-release/foit-categories-test.exe --module-dir output/native-compare-deps --out build/destination-audit/categories-integrated.json
```

Final validation passes:

- 2,063 direct original category/reset comparisons, with zero differences.
- All 18 character suites, both script/category tests and the rollback gameplay
  suite: 21 CTest tests, zero failures or skips. Four audit tests and three
  existing coverage tests also pass.
- All 20,166 saved gameplay comparisons across 3,174,528 frames, with zero
  gameplay/restore differences; Filia's reversed order also agrees. The 1,225
  original action misses and 36 unsupported controls retain their prior grades.

The rebuilt application is `runtime/skullgirls-main-menu.exe`. Its SHA256 is
`ef79cec4259b0c4c4933660a04155ce96f3ee23511be8ff0923f2247fdeab3ec`.
Validation, current executable identities, changed-source hashes and local
evidence hashes are recorded in the [checkpoint](checkpoints/destination-audit.json).
The original C64 binaries, source snapshots and reference banks remain separate
evidence. The gameplay comparison reused those saved original banks; only the
new category fixture executes additional original instructions in this pass.

## Remaining estimate

The earlier **300–600 engineering hours** for full character parity remains a
provisional planning range, not a measured completion date. This pass resolves
the finite fallback inventory and one shared runtime gap; it does not establish
throughput for completing legal routes and mixed-team interactions. Original
functions remove much of the uncertainty about intended behavior. A tighter
estimate needs a completed route batch with original-positive end-to-end checks,
especially for the 176 team and 38 assist-dispatch destinations.
