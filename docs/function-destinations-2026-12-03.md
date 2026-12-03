# Native script destination recovery

The installed `D:/Steam/steamapps/common/Skullgirls/SkullGirls.exe` has SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`, matching
the local `output/SkullGirls.cpp` export. This pass used that matching pseudocode
for comparison; no new disassembly or Ghidra function discovery was performed.

Two omitted destination paths are now implemented in the shared FOIT evaluator:

- Opcode 8 reads a source slot's initial value through the behavior represented
  by `FUN_0048c0d0`, then uses the ordinary assignment destination resolver
  (`FUN_0048c150`). Previously the reconstruction supported only numeric local
  destinations; enabled team and boolean destinations now work too.
- Opcodes 0x26/0x27 query category membership through `FUN_00491b40` in the native
  dispatcher. The reconstruction already supported numeric/team destinations;
  it now supports enabled boolean destinations as well.

Tests cover positive and zero default values, absent defaults, unsupported
destinations, category membership and its negation. Existing host restrictions
on available state remain in force. Related-entity default lookup and native
bit conversion for arbitrary fractional values remain outside this pass.

These changes do not establish complete executable parity. The existing export
index's complete function bodies are distinct from the playable reconstruction's
remaining unimplemented engine behavior.

Validation: Windows Release build succeeded; all 37 CTest cases passed
(`ctest --test-dir build -C Release --output-on-failure -j 2`, 136.66 seconds).
The portable runtime executable matches the Release executable by SHA-256.
The export index contains 16,872 exported entries and 70 thunks, with no exported
entry lacking a body marker. Existing working-tree edits were preserved.
