# Marie Dust Bunny team and contact panel

The private C61 panel uses legal QCF+LP/MP/HP inputs, requests regular tags at ticks 90 and 440, presses a fresh LP at 790, and continues through tick 1242. Marie, Filia and each Bunny retain their original actor objects during both original handoffs. The panel covers both player slots and facings against Marie and Filia. Separate no-tag LP and HP controls remove only the two tag chords. The returned LP proves actionability without assuming Marie's facing after TagIn_Ride.

All 40 original controls reach their intended summon, role/recovery milestones: 24 tag inputs and 16 no-tag controls, 49,720 original ticks. The standalone host observer records every tick and child, restores at tick 80 after a six-tick divergent branch, and compares the entire shipping checksum as well as its observation string for every remaining tick. Both C61 baseline and the RNG candidate have zero rollback differences across 49,720 ordinary and 46,520 restored ticks. A strict match requires child count, move, zero-based record, remaining ticks, pose, and binary32 X/Y/local VX/VY equality. Equal original misses, stops and failures retain their grades.

## Narrow RNG patch

`patches/marie-bunny-shared-rng.patch` routes only Marie child 33 to the existing shared `training_rng_state` path in `advance_practice_effects`. Original operand routine `0048BE70` consumes a 15-bit LCG draw; C61 otherwise sends Bunny's cosmetic idle choice through the child-local xorshift fallback. The patch reuses the established match-stream implementation and the installed idle records.

The frozen candidate matches all eight no-tag LP controls, all eight no-tag HP/contact controls, and all 16 LP/MP tag controls with no child-field or restoration differences. It preserves the eight HP tag failures. Baseline versus candidate counts are:

| Panel | C61 baseline | RNG candidate |
| --- | --- | --- |
| 24 tags | 7 matched, 17 different | 16 matched, 8 different |
| 8 no-tag LP | 2 matched, 6 different | 8 matched |
| 8 no-tag HP/contact | 2 matched, 6 different | 8 matched |

The tag bank retains 1,346 physics differences in both builds. Its animation differences reduce from 1,473 to 640. The 640 remaining observations accompany the HP contact/attachment divergence; they are never graded as presentation passes. The no-tag LP bank's 357 animation differences become zero.

The supplied patch is privately validated and has not been applied to shared source by the Marie worker. The previous velocity-clearing candidate is rejected: it worsened the no-tag control from 42 to 133 physics differences, beginning at tick 79. It remains separately preserved under `build/marie-accept-c61/candidate-solo.json`.

## Native fixture corrections and limits

Two scoped native context corrections are independent of the runtime patch. The reserve's original camera-edge routine `0049BC5C..0049BFC9` publishes slot 0D before each reserve update, allowing authored JumpToOffscreen exit links to produce readiness naturally. The fixture does not assign readiness slot 96.

Original child allocation `0049A260 -> 005A83F0 -> 00495F80 -> 00491850(1)` initializes the entity class byte at 2D0 to one. The general scene child fixture clears that byte, disabling original category query `00491B40`, including Bunny Die's previous-move category test. `BunnyObjects` executes `00491850..00491866` with the original argument for Bunny 33, retaining its legal spawn state. That corrects a false 15-pixel Y discrepancy at tick 213: no-tag LP now has zero physics differences against unmodified C61. This is a native-fixture correction, not a runtime physics fix. Older uncorrected pilots remain separate artifacts.

Eight HP tag cases still differ at attachment, first at tick 194 against Filia or 196 against Marie. The HP no-tag controls match contact exactly. Detailed original and host context in `contact-context-tag.json` and `contact-context-host-details.log` explains the left-facing mirror: native target X is 1250 while the host target is 1270. Facing, scale, pose 6/15, local hurt rectangles, Bunny attack rectangles and the zero-damage descriptor agree. The relevant world hurt edge is therefore 1332 in native and 1352 in the host; Bunny's attack-left reaches 1346 at tick 195 and 1324 at 197. Each takes its attachment link the following tick. This evidence does not justify a shared callback delay or physics change. The native resource fixture omits full incoming-point body separation/contact, and regular-tag role timing is being audited separately. The eight strict differences remain stage-context limits; neither the child matches nor the final Stand milestone establishes full tag-stage combat equality.

## Pins, reproduction and remaining acceptance

`build/marie-accept-c61/freeze.json` verifies all 118 copied normalized source files against C61 aggregate `4b4240ed2355eb5654e7e457e4747e23c9cc0516b2c01b7988bc9b881840816c`, while separately pinning 134 raw copied source/support/binary files. `observer-pins.json` and `rng-observer-pins.json` additionally pin the observer source, fixture, compile/link responses, objects and executables. The scripts verify every pinned byte before and after host replay. Baseline observer SHA256 is `2d01d245562e1d3686cff2c096d70db4fddf8e7549eedb9878d725b268a45231`; the RNG candidate is `89db4fedc3172c0706fe913cb092e334b2ef4d55990ae1a81f7da36c4ca8a7cb`. The C61 full combat survey used trace `2187c3714e060bcafa69624a72d08db6efdbeec07591018160634d5dc3ddce05`; these independent observers do not attest a newer shared build.

```powershell
python tests/test_marie_bunny_evidence.py
python scripts/marie_bunny_verify.py
python scripts/marie_bunny_team.py --build build/marie-accept-c61 --out build/marie-accept-c61/tag-replay --reference build/marie-accept-c61/native-class-final/original.json --host build/marie-accept-c61/marie-bunny-team-rng.exe --host-pins build/marie-accept-c61/rng-observer-pins.json
python scripts/marie_bunny_solo.py --build build/marie-accept-c61 --out build/marie-accept-c61/solo-replay --reference build/marie-accept-c61/solo-class-final/original.json --host build/marie-accept-c61/marie-bunny-team-rng.exe --host-pins build/marie-accept-c61/rng-observer-pins.json
python scripts/marie_bunny_contact.py --out build/marie-accept-c61/contact-replay --host build/marie-accept-c61/marie-bunny-team-rng.exe --host-pins build/marie-accept-c61/rng-observer-pins.json
python scripts/marie_move_coverage.py --native-panel build/marie-accept-c61/native-class-final/original.json --comparison build/marie-accept-c61/tag-rng-final/comparison.json --out build/marie-accept-c61/coverage-replay
```

The tag command intentionally exits nonzero while HP differences remain. Five offline evidence guards pass, covering strict animation/physics grading, rollback failure, preserved original grades, complete output parsing and byte-seal mutation rejection.

The reusable destination audit retains 555 root moves, 133 input destinations, 10,020 ordered input links, 873 unique serialized conditions, 56 explicit positive targets and 44 destinations displayed in agreeing survey trials. It does not infer ordinal or source/window coverage from identical condition bytes. `coverage-final/acceptance-queue.jsonl` lists 90 unresolved destination/immediate-dispatch rows, all 24 Bunny team contexts with their child grades and open full-stage status, 51 authored assist ordinals, and 504 held-intro slot/facing/seed/button contexts. Full acceptance remains open for complete point/body contacts, other summons and Mortuary/reflection/capture interactions, assist loadouts, DHC/Alpha Counter/KO handoffs, ordered input windows, rendered sprites/palettes and audio. No authored destination is labelled disabled from an absent witness.
