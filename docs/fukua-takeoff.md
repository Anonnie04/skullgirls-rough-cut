# Fukua takeoff inputs

The separate takeoff panel covers 56 inputs and 6,080 original ticks against Fukua and Filia, in both player slots and physical directions. The frozen W53 report and exact inputs are in `build/roster-takeoff-w53/fukua`.

All 48 aerial normal inputs differ on W53 trace `ddd61772`. After four idle ticks and four held Up ticks, the original accepts the fresh attack on tick 8 while the host remains in the jump rise. Original LP enters move 107, zero-based record 1, pose 327, with one tick left, height 32 and vertical speed 30.5. The other five normals enter their own authored records on the same tick. All 48 first-frame expectations were checked against the stored original observations.

The eight backward-walk-to-crouch controls agree throughout, but the original does not display the requested Crouch destination. Their original `unreached` grades remain notes. Every original reaches its final input, and ordinary and restored W53 playback agree.

`tick_fukua` now reuses its ordered command scan and meter-gated entry through `animate_with_takeoff`. Its existing immediate super-meter rescan remains the callback. The world-coordinate motion handoff, floor masking during successful command throws, shadow and projectile scripts, and subsequent landing logic retain their existing paths.

Twelve focused checks exercise all six normals in both facings. They check the original move, pose, zero-based record, duration and motion, then compare 32 updates after restoring the fighter immediately before the attack, including its meter state and hitstop.

```powershell
build/roster-current-release/fukua-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build build/roster-w55 --cases build/roster-takeoff-w53/fukua/inputs.jsonl --out build/fukua-agent/takeoff-w55
```

Use the rebuilt trace with the unchanged pinned exporter. Input SHA-256 is `25485b24b7edeee01b8a5182fb85059227dd1db58843713c03245372218b5c8d`; original bank `bd884213035e0ed63ca900a1d94fe64461c619e211c58c2c35665e5429de8162` remains reusable in `build/.roster-reference`. Rebuilt verification is required before counting the correction as matched.

This panel does not complete Fukua's wider first pass. Shadow interruption and refund combinations, five-bar throw team interactions, live combo-earned burst and OTG, and presentation still require separate evidence. The existing 1,136-input combat survey and command-throw comparisons retain their recorded scope.
