# Peacock super report — 29 December 2026

**30 December follow-up.** The local development run now passes 52/52
cases with 19,952 ticks and 8,560 rollback ticks. See the
[contact and landing investigation](polish-01.md#peacock) for the two
independent causes of the close-range differences. The results below
describe the earlier executables.

The user reported that Peacock's punch super starts its animation but loses the
large initial laser; the later small-projectile barrage still fires. They also
reported supers appearing during button mashing and specifically requested tests
with distance between the fighters.

## Executable identification

- Reported executable: `build/Release/skullgirls-main-menu.exe`, modified
  14 December 2026 at 01:11:22 UTC, SHA-256
  `9ea9a5fa6f1c823e8bf2bf79e0ce0c2581b45e8ecd79d10559744e3fb8a0e3bb`.
  Its build directory retains the old Win32 configuration.
- Local playable executable at the time of this report: `runtime/skullgirls-main-menu.exe`, modified
  29 December 2026 at 11:11:17 UTC, SHA-256
  `6c8712d11c1a94041a5ffed876c101f2f6ae43282856c662b9935b85f96646ad`.
  This matches the frozen `d1d27bb` Replay UI application receipt and the
  `build/roster-current-release` application binary at that checkpoint. The later
  [Dahlia repair pass](dahlia-user-report-2026-12-29.md) supersedes the staged binary;
  the hash here remains the Peacock comparison receipt.
- The recorded repair for a stale movement category cancelling the primary Argus
  beam is already present in commit `cdf9644`, dated 14 December at 22:03:47 UTC,
  after the reported executable was built. See
  `projectiles-and-menu-2026-12-14.md`, Peacock section.

The old executable was preserved. Its observed live failure was not independently
replayed in its GUI; its age and the existing repair support the explanation,
while the fresh checks below establish current bounded behavior.

## Fresh checks

Evidence is under `build/peacock-user-report-2026-12-29/`; `manifest.json` pins
the tested binaries, new test sources, reports and images.

- Existing `peacock_supers.py --group argus --fresh --check-order`: **8 native
  comparisons / 3,040 ticks matched**, including both opponents, player slots
  and facings at a 510-unit starting gap.
- New `check-peacock-reported-super.py`: **32 negative-input cases matched**.
  Neutral two/three-punch mashing, alternating/random punches, held forward or
  down plus punches, missing-diagonal input and expired motions selected no
  super in either the current host or original native fixture.
- **20 distance cases** use actual down, down-forward, forward+two-punch input.
  They cover both player slots/facings and initial gaps 300, 510, 1,000, 1,600
  and 2,400. The camera constrains the two largest gaps to **1,317 units**;
  these are maximum-separation checks, not claims of 2,400-unit sustained spacing.
- All 20 produce the same **seven primary beam segments**, beginning at tick
  88 and ending at tick 134 (**47 observed ticks**) in host and original.
- **16/20 complete distance timelines match**. The four 300-unit cases have
  a later barrage discrepancy, described below. Do not record 52/52 as passing.
- New `peacock-moves-test --argus-distance` renders through the actual camera,
  effect ordering and software compositor. **20 cases passed on each depot**:
  40 executions, with 40 paired full-scene/isolated-beam PNGs pixel-identical
  across depots. Long-range right-facing and left-facing scene images were
  visually inspected. These checks do not certify the hardware renderer.

Native execution uses the existing local original fixture: command matching
`0046DC00` / `0046DD60`, record processing `0049A7F0`, child setup
`0049A5CE..0049A60D`, and the existing contact/reaction routines. Full retail
GUI equivalence is outside this fixture's scope.

## Separate open barrage discrepancy

All four 300-unit cases first differ at tick **170**, after the primary beam
has ended. The native fixture counts two small-laser contacts that tick; the
host counts one, then the other at tick 171. Point positions and projectile
positions agree before contact. This is one shared discrepancy reproduced in
four configurations, not four missing functions.

`close-followup.json` preserves both traces. The next investigation should prove
the original's within-tick contact and hurtbox-update order before deciding
whether the host or the comparison fixture needs correction. No runtime change
or original-fixture correction was made on this evidence alone.

The first two exploratory input-distance runs stopped on missing observation
fields in the reporting code (`entity`, then `pose`); these are infrastructure
errors, retained separately. Run 3 completed with the four disclosed differences.

## Accounting and reproduction

**New gameplay implementations: 0. Existing gameplay repairs this pass: 0.**
New work is diagnostic/regression coverage. The primary beam and command rejection
are existing behavior verified, and the close-range barrage discrepancy remains
open. The prior replay-development work is preserved separately.

```powershell
python -X utf8 -B scripts/check-peacock-reported-super.py --build build/remake-replay-runtime/verified-ui-1 --data runtime/data02 --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --modules output/native-compare-deps --out build/peacock-user-report-new
cmake --build build/roster-current-release --parallel 2 --target peacock-moves-test
build/roster-current-release/peacock-moves-test.exe runtime/data02 --argus-distance
```

Use a fresh output/working directory for reproduction to retain the captured
evidence. The full remake task remains paused; this report does not close a
broad acceptance gate or certify a new release.
