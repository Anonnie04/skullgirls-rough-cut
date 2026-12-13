# Beowulf and Umbrella combat audit follow-up

13 December 2026. This local follow-up addresses the two combat failures
recorded in the Preview 6 audit. It does not establish complete character or
original-game parity, and it does not publish new packages.

## Beowulf: grounded heavy kick cancelled as a landing

The original FOIT move 124 (`s.HK`) temporarily writes physics mode `0x3b = 2`
during startup. Gravity can therefore produce negative vertical velocity while
the fighter remains on the floor. Its later records install the 975-damage hit.

The host's landing test accepted either previous positive height or negative
vertical velocity. In the failing trace, the kick was still in move 124 at
tick 6, then had entered landing move 45 by tick 9 without installing a hit.
The floor contact was incorrectly cancelling a grounded attack.

`tick_beowulf` now requires an airborne-to-floor transition for the generic
landing handoff. Downward velocity by itself is insufficient when the tick
began grounded. Authored special landing branches are retained. The original
move data, damage, hitboxes and startup duration are unchanged.

The live combat test now explicitly requires move 124 to remain in its startup
while grounded gravity is active, then requires damage and recovery in both
facings. The full Beowulf suite also exercises air normals, movement, commands,
meter, throws, chair behavior, finishers, Hype, teams, combos and rollback.

## Umbrella: j.HP fixture landed before the active loop

The original move 171 (`j.HP`) has no startup hit descriptor. Move 172's live
conditional records install the 150-damage attack. The old combat fixture
started both fighters 300 units above the floor with no upward velocity. In
that trace, Umbrella reached the floor during startup and returned through her
landing sequence without entering the active loop. Zero damage was the correct
result for that setup.

The j.HP hit fixture now starts at height 600 so it can reach the authored
active loop. A separate regression retains height 300 and requires that it
correctly whiff without entering the loop or acquiring a hit descriptor. Both
cases run in both facings and require recovery to ground control. The test also
checks the original startup records contain no hit descriptor.

No Umbrella move logic, startup duration, damage or hitboxes were changed to
make the test pass. Her full suite now proceeds through the previously blocked
combat checks, bubbles, rollback and team checks as well as its earlier Hunger,
command and capture coverage.

## Verification

```sh
cmake --build build-netplay-host --config Release --target combat-regression-check -j 4
build-netplay-host/Release/beowulf-moves-test.exe runtime/data02
build-netplay-host/Release/umbrella-moves-test.exe runtime/data02
ctest --test-dir build-netplay-host -C Release --output-on-failure -R "^(beowulf-playback|capture-moves|movement-moves|damage-moves|netplay-moves)$" -j 2
```

All seven focused checks passed on Windows x64: the two full asset-backed
character suites and the five playback/capture/movement/damage/rollback
regressions. The five-check CTest run completed in 46.70 seconds. This closes
their recorded failing checks: one engine correction and one invalid hit-fixture
assumption, with explicit hit/whiff coverage for the latter. The original
Preview 6 **60/63** result remains a historical full-suite result; no fresh
complete-suite pass count is inferred from these focused reruns.

The rebuilt app and `runtime/skullgirls-main-menu.exe` match SHA-256
`4DA180C131786A2B277543C1041DBC8637E5E2678FDA2AC525E01CDB62BC4798`.
The Beowulf test also drops an obsolete diagnostic that indexed a nonexistent
child 51; none of its damage/recovery assertions were removed.

Full move-by-move retail comparisons, the checklist's remaining specialized
callbacks and Linux asset-backed acceptance remain separate requirements.
