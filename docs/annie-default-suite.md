# Annie C63 default suite

The sealed C63 executable fails `Annie combat damage move=118 facing=0`. Its mirrored combat fixture resets the scene at the previous starting coordinates, then teleports the fighters. This leaves facing, camera and previous body origins initialized for another placement. The subsequent chain fixture repeats that preparation after the team checks.

The private correction assigns the same intended starting positions before each reset. The combat gaps remain 100, 330 or 45 units according to the same move selection, and the chain gap remains 100. Both original facing assignments, all moves, every damage/capture/recovery assertion, snapshots, team checks and presentation assertions remain intact. Runtime source is unchanged from sealed C63, aggregate `b282c2c98f7909669326592a82046ebce3ec8120437eb4e3248965140497e8f5`.

Original paired actor/contact controls for Annie versus Parasoul at the initialized 100-unit gap produce one s.LP hit for 300 damage on tick 6 in both directions. An independently driven native hit-confirm chain produces three hits, a 157.5-unit owner rise and recovery to Stand in both directions. These are original positive controls for the initialized contexts; their adaptive input timelines are not claimed as exact full-combo parity against the unit fixture.

The private Windows Release executable passes the complete default suite. The receipt confirms byte-identical assertion fragments and pins the copied source/library inputs, both executables, private test source, patch, compile log, passing default log and original measurements. No preview-only substitute or reduced suite is counted as that pass.

Evidence is under `build/annie-default-c63`:

- `receipt.json` and `inputs.json`
- `default2.log`: complete passing default invocation
- `native-controls.json` and `native-chain.json`: independently measured original contexts
- `annie-default-fixtures.patch`: two test-preparation hunks, passing `git apply --check`

```powershell
build/annie-default-c63/annie-default.exe runtime/data02
```

Integrating and rebuilding the patch remain separate from this private verification. This default-suite pass does not close Annie's previously recorded move, team-timing or presentation acceptance gaps.
