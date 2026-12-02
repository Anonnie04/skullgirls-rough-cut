# Executable comparison and missing function recovery

Compared the local Steam `SkullGirls.exe` with the Ghidra export and project.
All three identify executable SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

## Pseudocode export

Before recovery, all 16,870 successful entries in `output/functions.tsv` had
exactly one corresponding body in `output/SkullGirls.cpp`. Two other functions
had failed the exporter's 20-second decompilation timeout:

| Address | Result |
| --- | --- |
| `00401008` | Recovered error-code-to-name function, including Windows error strings. Ghidra retains five pairs of switch/jump-table warnings; this is not a fully validated reconstruction of every branch. |
| `0049e470` | Recovered the missing function body referenced by other exported functions. Argument types/calling convention remain Ghidra's estimates. |

`scripts/RecoverMissingFunctions.java` retries failed index entries with a fresh
decompiler and a 300-second timeout. It checks the export's executable hash
against the Ghidra project. Run through `analyzeHeadless` with `-readOnly
-noanalysis`, the existing `Skullgirls` project, and `-postScript
RecoverMissingFunctions.java <absolute-output-directory>/recovered`.
The script writes separate fragments for review; it does not merge them or
modify the database. The two reviewed fragments have been appended to the
local export and their index entries updated.

After merging: **16,872 unique bodies, zero failed index entries, 70 separately
indexed thunks**. The output/project directories remain ignored by Git, as
before. This measures completeness against the existing Ghidra function index;
it does not prove that Ghidra discovered every function in the executable.

## Playable script evaluator

Added three missing operations to `apply_foit_assignment`, independently
checked against the installed executable's x86 instructions and the exported
`FUN_0048c260` dispatcher:

| Opcode | Behavior | Native evidence |
| --- | --- | --- |
| `0x0d` | `atan2(B, A)` in degrees; a zero vector returns positive zero | `0048c4e6–0048c539` loads B then A onto the x87 stack, calls `006f1150`, rounds to float, multiplies by 180 and divides by float pi. Its normal helper path uses `fpatan` at `007023cf`. |
| `0x74` | `(C-A)/(B-A)`, reading the old destination C; equal endpoints yield zero; no clamping | Dispatcher case `0x74` in `FUN_0048c260`. |
| `0x75` | Inverse cosine in degrees | `0048c3fe` calls `006f1180`; fallback `007029af` computes acos, including zero for +1 and pi for -1. Result rounds to float before multiplying by the double constant at `00807de0` (`57.29577951308232`). |

The runtime retains its existing policy of preserving destinations when an
operand is unavailable. Inverse cosine outside [-1,1] and nonfinite inverse
interpolation results also preserve the destination; these guards are not
claims of identical native exceptional-input behavior. Standard-library math
is not asserted to be bit-identical to the original CRT.

Regression cases cover angle axes and quadrants, signed-zero vectors, missing
operands, inverse interpolation/extrapolation, reversed/equal endpoints, and
inverse cosine endpoints/domain rejection. These additions do not complete
the reconstruction's remaining character, networking, or other gameplay gaps.

## Validation

The full Windows Release build succeeded. All 36 registered CTest cases passed
(`ctest --test-dir build -C Release --output-on-failure -j 2`, 180.18 seconds),
including the new script regressions. The portable preview was updated by the
normal build step and its SHA-256 matches the Release executable. A second
read-only Ghidra run compiled the final recovery script and verified that the
updated index has no failed entries to retry. Existing unrelated working-tree
edits were preserved. Linux and exhaustive native gameplay equivalence were
not tested.
