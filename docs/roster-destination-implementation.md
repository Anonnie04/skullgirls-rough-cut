# Destination implementation and original-entry checks

The implementation pass confirms **290 of the 1,644 residual destinations**
through legal input replays. **17 are newly implemented authored DashBranch
paths**; the other **273 already executed and now have direct entry evidence**.
The remaining **1,354 are not yet verified complete**. These are bounded
destination checks, not full-character acceptance or proof of every incoming
link. Pseudocode and generic interpreter support alone do not receive credit.

The [per-destination ledger](../build/destination-implementation/implementation-ledger.json)
contains all 1,644 dispositions and the supporting case IDs and entry ticks.
The [checkpoint](checkpoints/destination-implementation.json) pins the final
sources, binaries and verification reports. The older
[pseudocode audit](roster-destination-audit.md) remains a historical baseline.

## Runtime changes

- All 17 non-Filia adapters now enter the original DashBranch, execute its
  script, and scan its ordered conditions. Previously they skipped that
  destination and selected forward/backward movement directly. The original
  selection, entry and record functions are `004985c0`, `0049cdf0`, and
  `0049a7f0`; the installed tables supply each character's actual branch.
- The shared evaluator implements operation `0x2f` from `0048c260`: select
  the actor's side, scan all three ordered team entries, and test authored
  plus dynamic categories through `0069dc70`. The practice runtime supplies
  point, assist, departure and reserve category context.
- Operation `0x36` in `0048ce00`/`0048c260` reads the character definition's
  voice selection at `+35c`, with zero for noncharacters and integer
  truncation of the requested value. `00493a00` and `0057bd80` identify the
  field and its English, Japanese and alternate-voice values. Root, owner,
  opponent and contact bindings retain this query context.
- The prepared regular-tag implementation is integrated. It follows
  `0058a190`'s positive-request loop and the measured portion of `005a6a90`,
  retaining real outgoing and bench actors, their authored availability,
  team order, meter transfer, child attachment and independent clocks.
  Rollback owns and restores these actors and query contexts.

The voice and team-category operations are used by Umbrella's taunt and
Dahlia's second standing light punch, heavy counter and teleports. Implementing
those shared operations does not by itself certify those entire destinations.

## Counting and validation

`scripts/verify-roster-destinations.py` replays 1,114 positive input cases in
both player positions and facings. An observer records original
`FUN_0049cdf0` entries without changing the executable or emulated state.
The host observer records its actual runtime entries and excludes the
duplicate handoff from a movement adapter to its authored player.

Credit requires matching entry ticks, the complete gameplay trace, and an
identical restored replay. This confirms 277 explicitly targeted destinations
and 13 additional residual destinations encountered during those same cases.
Meter-rejection controls are excluded from positive selection. Umbrella's two
ground-throw dispatchers remain uncredited: their visible gameplay agrees,
but the host observer misses the original return entry after the capture.

The new queries pass 2,336 direct original-executable comparisons. The existing
dynamic-category port also passes its 2,063 original-executable checks.
The integrated tag code passes the original three-member panel (34,560 actor
observations, 28,020 record/timer observations, 304 emitter events, and 258
visible bike observations), the 20 contact cases, the older clock panel, and
4,808 independent Annie observations, including restored execution.

The final application build succeeds. All 22 character/script/rollback tests
and seven Python audit tests pass. The 20,166 frozen regression cases retain
their prior results across 3,174,528 compared frames, with zero gameplay or
rollback differences. Original unreached and unsupported cases retain those
grades; they are not promoted to completed coverage. The checkpoint records
the final binaries and reports.
The original executable, installed FOIT data and sealed C64 reference banks
are unchanged.

Reproduce the entry comparison with
`python scripts/verify-roster-destinations.py --out build/destination-implementation/entries-positive`.
Then run `python scripts/roster_destination_implementation.py` to regenerate
the conservative ledger, including the additional destinations encountered
during those cases. The builder requires every character report and pins its
inputs and original/host entry observations.

| Character | Confirmed from residual list | Still unverified |
|---|---:|---:|
| Parasoul | 18 | 78 |
| Peacock | 21 | 73 |
| Umbrella | 4 | 76 |
| Cerebella | 14 | 78 |
| Ms. Fortune | 14 | 81 |
| Painwheel | 8 | 80 |
| Valentine | 23 | 76 |
| Double | 14 | 67 |
| Squigly | 28 | 86 |
| Big Band | 16 | 69 |
| Fukua | 17 | 70 |
| Eliza | 17 | 106 |
| Beowulf | 24 | 106 |
| Robo-Fortune | 11 | 85 |
| Annie | 24 | 78 |
| Black Dahlia | 15 | 78 |
| Marie | 22 | 67 |
| **Total** | **290** | **1,354** |

## Remaining work

Most uncredited destinations need their specific assist, recovery, defense,
intro, stance, or team context exercised and compared. Several normal
dispatchers still use adapter selection shortcuts. The tag port does not
complete the original IPS-tree transfer, captured-actor tail, negative-request
rotation, or every guard/DHC/KO/snap interaction described in
[the original-function dependency map](regular-tag-three.md). No generic
replacement is counted as proof of those behaviors.
