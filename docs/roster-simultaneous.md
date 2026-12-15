# Mirror trades through recovery

The extended comparison matched **136 of 136 mirror inputs and 18,360 of 18,360 frames** on Windows trace `49669b5e`. Each of the 17 fighters used standing light punch and crouching light kick against themselves. Both horizontal orientations and both tested-player assignments give eight rows per fighter. The player assignment changes the label on a symmetric input, leaving 68 distinct physical streams. Each stream lasts 135 ticks.

These are the same cases as the earlier [impact diagnostic](roster-inventory.md#frozen-windows-verification). The new run preserved all 1,492 measured ticks preceding the old simultaneous-strike stop and all 1,660 observations through the first impact. The 136 cases count once in a full combat report that uses the extended fixture. The historical impact totals must stay separate.

## Original replay

The adapter in [roster_simultaneous.py](../scripts/roster_simultaneous.py) accepts a single simultaneous mirror normal followed by neutral input. It uses the installed move definitions, both original attack and hurt rectangles and the original x86 routines. Host observations never supply missing reference frames.

1. The ordinary paired replay advances to the simultaneous descriptors. Both players must enter the requested move, have eligible attack rectangles and have no previous contact. Black Dahlia installs a descriptor before the kick can touch. The fixture follows the inactive startup only while both attacks stay in the required move.
2. [roster_trades.py](../scripts/roster_trades.py) packs the live descriptors and runs the two mode-1 calls to `0049e470` before either incoming script. Both must be accepted, unblocked and damaging. The original selects the incoming script for each victim. The first reaction must put both players in hitstop.
3. The same two points retain their input histories, state and viewport. On every subsequent tick the replay samples the prior stop clocks, runs the original freeze or active update for each point, applies push forces, updates stun, then separates bodies. A new eligible strike, capture, projectile or super flash stops the measurement.
4. Each victim must return through the installed Stand move and end grounded with no hitstop, stun or live attack. Fukua's Stand continues into its authored Stand_Loop. The observed returns to Stand fell between ticks 33 and 66 inclusive.
5. A new pair repeats the entire input with both the contact calls and incoming dispatches reversed. The pre-contact states and every emitted observation must agree exactly across the two orders. Any order-dependent observation stays unsupported. The host is then compared to the original and to its own restored replay.

This checks the visible outcomes of the two possible contact orders. It does not establish the ordering of arbitrary scene entities. Follow-up attacks, buffered trade cancels, hidden counters, multi-hit collisions and different-character trades remain outside this fixture. The separate Windows `movement-trades` regression exercises cancel state.

## Reproduction

Use a separate report folder to keep the filtered results apart from the full combat ledger.

```powershell
python -B scripts/compare-roster.py --build build/roster-w21 --category trade --out build/roster-simultaneous --fast --jobs 2
python -B tests/roster_simultaneous_test.py --reports build/roster-simultaneous
```

The second command checks every cached stream for simultaneous hits, damage, stop, return to Stand, physical-stream identity and complete player and facing coverage. It also runs the adapter unit tests. Run it without `--reports` for unit tests alone. Use `--fresh` on the first command to remeasure the originals. A custom cache needs the same `--cache` path in both commands.

The full comparator enables [roster_extensions.py](../scripts/roster_extensions.py) on both the normal worker and isolated retry paths. It includes the adapter and contact helper in the original bank key. Older truncated references cannot satisfy a mirror trade request. The standalone impact diagnostic continues to use its original configuration.
