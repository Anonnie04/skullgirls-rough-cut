# Squigly takeoff inputs

The separate first-airborne-frame panel covers 56 inputs and 6,080 original ticks. Six aerial normals are tested against Squigly and Filia, in both player slots and physical directions. Eight additional controls walk backward and then crouch. The frozen inputs and W53 report are in `build/roster-takeoff-w53/squigly`.

All 48 aerial inputs differ on W53 trace `ddd61772`. After four idle ticks and four held Up ticks, the original accepts the attack on tick 8 while the host remains in JumpRise_N 76 and loses the fresh edge. Original LP enters move 134, zero-based record 1, pose 335, with one record tick left. Its height is 32 and vertical speed is 30.5. The other five normals enter on the same tick with their own authored first records. The correction must preserve that one existing motion integration.

The eight walk-to-crouch timelines agree in full but do not display the requested Crouch destination in the original. Their `unreached` grades remain notes. All original traces complete, and ordinary and restored W53 execution agree across every input.

`tick_squigly` now supplies its existing ordered command scan and meter-gated entry through `animate_with_takeoff`. Its existing immediate super-meter rescan is retained. Stance charge storage, release selection, the world-coordinate motion handoff and later divekick landing logic keep their existing execution paths. The command still rejects Raging Dragon while its separate child capture/counter lifecycle remains unverified.

Twelve focused character checks cover all six normals in both facings. They check the original move, pose, zero-based record and duration, plus height and vertical speed. A copied fighter from immediately before the attack must reproduce the accepted input and 32 subsequent updates, including both stance-charge flags.

```powershell
build/roster-current-release/squigly-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build build/roster-w55 --cases build/roster-takeoff-w53/squigly/inputs.jsonl --out build/squigly-agent/takeoff-w55
```

Use the rebuilt trace and unchanged pinned exporter in the new snapshot. The input SHA-256 is `98e1f7158fda09902b9ad490d5a7ec7e6dd8f86b6d1f4c2714c9203c0da6475b`. Original bank `d10ff145b1f14e59097ebbd10395044420a71b2f06e392c0f1e40ef568ba7cab` remains reusable in `build/.roster-reference`. A rebuilt native replay is required before counting the source correction as verified.

This panel does not complete Squigly's wider first pass. Full stance-release and partner interruption boundaries, the Raging Dragon child/counter lifecycle, live combo-earned burst and OTG, and presentation still need their separate evidence. The existing 1,184-input combat survey retains its recorded scope.
