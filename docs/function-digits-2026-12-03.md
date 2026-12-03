# Executable comparison: decimal script functions

The installed `D:/Steam/steamapps/common/Skullgirls/SkullGirls.exe` has SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`, matching
the local Ghidra export. The existing index has 16,872 exported functions and
70 thunks. Every exported entry has a body marker, and every `FUN_` address
referenced in the export is indexed. This check does not establish that Ghidra
discovered every native function.

The playable evaluator omitted the native decimal-digit helper and all 60
operations that use it. This pass implements them in `src/foit_script.cpp`:

| Opcodes | Operation |
| --- | --- |
| `0x37`–`0x40` | Extract digit 0–9 of A; digit 0 is the units position. |
| `0x41`–`0x4a` | Selected digit equals the integer threshold. |
| `0x4b`–`0x54` | Selected digit is less than the integer threshold. |
| `0x55`–`0x5e` | Selected digit is greater than the integer threshold. |
| `0x5f`–`0x68` | Selected digit is less than or equal to the integer threshold. |
| `0x69`–`0x72` | Selected digit is greater than or equal to the integer threshold. |

Extraction is arithmetic only. All 50 relational operations support both
arithmetic assignments and conditions. Arithmetic reads A/B and writes C;
conditions read A/C. Existing enabled local, team and boolean destinations
continue to use the shared write path.

## Native evidence

`FUN_005d4a60` at `005d4a60` builds `10^position`, returns zero if the source is
smaller than that divisor, then calculates `(source/divisor)%10`. Consequently,
negative sources and missing leading digits produce zero. The ten supported
positions require no signed overflow in the divisor.

The arithmetic dispatcher at `0048cac5` converts A with `cvttss2si`, subtracts
`0x37` from the extraction opcode and calls the helper. The relation path at
`0048cade` selects a digit by opcode group, converts B with `cvttss2si`, then
uses `sete/setl/setg/setle/setge`. The condition path at `0048d07b` performs the
same operations with C as the threshold. The implementation was checked against
these instructions as well as `FUN_0048c260` and `FUN_0048ce00` pseudocode.

## Reproducible native comparison

`scripts/compare-foit-digits.py` runs the original two dispatchers, operand
resolver, destination resolver and digit helper in Unicorn with synthetic
expression/entity memory. It compares their raw result bits with the built
`foit-digits-test --evaluate` runner. The executable hash must match the verified
build; no original game process is launched or original file changed.

Install `pefile` and `unicorn` into a Python environment (this run used
pefile 2024.8.26 and Unicorn 2.1.4), then run from the repository:

```powershell
python scripts/compare-foit-digits.py `
  --exe 'D:/Steam/steamapps/common/Skullgirls/SkullGirls.exe' `
  --runner build/Release/foit-digits-test.exe `
  --report output/foit-digits-native-comparison.json
```

If dependencies are installed in a separate directory, pass `--module-dir`.
The native comparison passed **48,598 cases with zero mismatches**, covering all
60 assignment opcodes and 50 condition opcodes, decimal boundaries, fractional
truncation, signed integer boundaries, negative inputs and seeded random values.
The report is retained in `output/foit-digits-native-comparison.json`.

The CTest regression independently checks explicit decimal strings, all digit
positions and relation groups, A/C condition operands, team/boolean writes,
unsupported destinations, unavailable operands, command conditions in both
facings and restored script state.

The full Windows Release build succeeded. All **38 CTest cases passed**
(`ctest --test-dir build -C Release --output-on-failure -j 2`, 197.33 seconds).
The normal build updated the portable runtime; its executable and the Release
executable have matching SHA-256
`24d1e67ce93012379112a24f637be5b50ff87a557d3939bc5700666fae0e0796`.
Linux was not tested.

## Limits

The existing evaluator policy for unsupported host state is preserved. Failed
or unrepresentable signed-int32 conversions leave assignments unchanged and
fail conditions. Native `cvttss2si` returns its integer-indefinite sentinel for
NaN, infinity and out-of-range inputs; equivalence is not claimed for those
inputs. Extraction resolves B like the native dispatcher but does not convert
or otherwise use it.

Other entity queries, character callbacks and engine behavior remain outside
this pass. Completing the exported function index is distinct from complete
playable reconstruction or exhaustive native equivalence. Existing working-tree
edits were preserved.
