# Big Band's air throw release

At tick 128 of `bigband.vs-filia.p1.air-grab.throw.r`, Big Band enters
`j.ThrowRecovery` with a zero value in slot 6F. The old fixture stopped
there because a zero-based lookup of a one-based throw record requires
a positive selector.

The original compares the selector with zero at 0049BB87. Zero takes
the branch at 0049BB96 to 0049BBED, skips the attachment call at 0049BBBF
and invokes 00497850. This clears both link pointers and commits the victim
once via 0049C7B0. The owner's separate commit follows. The victim retains
record 3 of `Throw_Stun` at tick 128 with 14,150 life and three hits.
The first independent reaction at tick 129 is move 326 against Big Band
or 278 against Filia. The replay ends at tick 176.

`scripts/roster_zero_release.py` validates the original link pointers
before entering the comparison and verifies that both clear without a
record change. Its scope is an attached Big Band in `j.ThrowRecovery`
during a regular update with an exact zero selector. Other selectors,
owners, moves and deferred captures keep the existing attachment path.
The test watches the executed instructions and the actor on each commit.

## Evidence

The isolated W37 comparison covered all 72 Big Band throw inputs in
both player assignments and facings, against Big Band and Filia.
All 11,968 previously measured ticks were identical. The 64 controls
were unchanged in full. The eight air grabs gained 49 ticks each,
bringing the total to 12,360. The aggregate digest over the sorted
pairs of case ID and complete native trace hash was
`cbbda07458b00bafbb7f9c1dbf182ed063595600d6ed1187ef0542dbe75a11a0`.
The host pilot matched all eight extended air grabs through tick 176,
including rollback. W37 reports and cache entries remain unchanged.

Run the original-only test from the repository root with the pinned
game files and the offline exporter.

```powershell
python -B tests/roster_zero_release_test.py --dump build/roster-w37/skullgirls-foit-dump.exe -v
```
