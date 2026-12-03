# Missing native palette queries

This pass adds two omitted script operations to the playable reconstruction,
using the matching installed `SkullGirls.exe` and its local pseudocode export.
Executable SHA-256:
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

| Opcode | Behavior | Native function |
| --- | --- | --- |
| `0x32` | Compare the selected one-based palette number with a truncated numeric argument. Supports both assignments (B) and conditions (C). Non-character entities report palette zero. | `FUN_00491b80`; dispatchers `FUN_0048c260` / `FUN_0048ce00`. |
| `0x1b` | Return R, G or B from the current character's selected palette. A is the color index; B selects channel 0, 1 or 2. Arguments truncate toward zero. Invalid indices/channels and non-character entities return zero. Alpha is excluded. | `FUN_004a18a0`, static lookup path of `FUN_00486560`; arithmetic dispatcher `FUN_0048c260`. |

## Runtime integration

`FoitScriptState` retains an immutable shared palette context. The original DDS
BGRA bytes and selected palette number are copied once into the selected
palette's cache, then shared by script states and rollback snapshots. They are
not embedded in each fighter/effect snapshot.

Bindings cover point fighters, intros, Filia's blockbuster playback, assists
before their first authored frame, incoming tag actors before their first
authored frame, and the handoff after completing or skipping an intro. Parent
contexts supply the selected palette to child queries. Related palette-number
queries bind self, owner, opponent and spawner through the existing effect
context resolver; deferred owner/spawner destinations retain the resolved result.
The effect host resolves random numeric arguments before binding a palette-number
query, preserving the existing random stream and snapshot reproducibility.

Ordinary child entities receive palette zero, following `FUN_00491c30` calling
`FUN_00491850(0)`. Character construction at `FUN_00495f80` calls that initializer
with 1. Root character proxies explicitly receive their selected palette.
The existing `palette_slot` field identifies a team member and is not used as
the character's native palette number.

Missing palette context follows the existing unsupported-host-state policy:
assignments preserve destinations and conditions fail closed. Supported writes
continue through the shared local/team/boolean destination resolver.

## Native comparison

`scripts/compare-foit-palettes.py` runs the original dispatchers and palette
helpers in Unicorn using synthetic entities and static BGRA palette memory.
It compares raw result bits with `foit-palette-test --evaluate` and rejects a
different original executable hash. This run passed **5,584 cases with zero
mismatches**, including every RGB entry in four synthetic palettes, character
and non-character contexts, fractional arguments, index/channel boundaries,
palette-number assignments/conditions and seeded random inputs.

With `pefile` and `unicorn` available, run from the repository:

```powershell
python scripts/compare-foit-palettes.py `
  --exe 'D:/Steam/steamapps/common/Skullgirls/SkullGirls.exe' `
  --runner build/Release/foit-palette-test.exe `
  --report output/foit-palettes-native-comparison.json
```

Use `--module-dir` for dependencies installed in a separate directory. The
report is retained in `output/foit-palettes-native-comparison.json`.

## Regression coverage

`foit-palette-test` covers unavailable context, one-based/truncated palette
matches, A/C condition operands, local/team/boolean writes, RGB ordering,
channel/index bounds, unsupported destinations, related entity queries in both
facings, deferred owner writes and shared snapshot data.
It also checks random query arguments and replay from a copied random state.

`palette-moves-test` loads real Filia and Cerebella FOIT data and original
palette DDS files. It verifies selected palette numbers/bytes, both player
contexts, intro completion, child spawn scripts, the first assist/tag record,
and a restored snapshot. Palette lists with gaps distinguish native palette
numbers from selection-list indices.

## Final validation

The Windows Release build succeeded after the random-argument ordering fix.
All **40 CTest cases passed** (`ctest --test-dir build -C Release
--output-on-failure -j 2`, 134.18 seconds). The final palette native comparison
again passed all 5,584 cases with zero mismatches.

The normal build updated the portable runtime. Its executable and the Release
executable have matching SHA-256
`81ffe159bb3d93987861ea9100e88394b0d5f371ff570581d9d90e9df02c4a63`.

## Remaining limits

This implements static selected-palette lookup. Native dynamic palette
transformations and the character-color helper's fallback through an entity
without palette data are not reconstructed here. Arbitrary related-entity
flags outside the effect resolver's supported contexts remain unsupported.
Nonfinite/out-of-int32 arguments retain the evaluator's existing guarded
behavior rather than claiming native exceptional-input parity. Linux and
exhaustive native gameplay equivalence are not established by these checks.
The host's existing random generator is not asserted to match the native RNG.
Other missing engine and character functions remain open. Earlier working-tree
edits are preserved.
