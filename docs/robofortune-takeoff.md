# Robo-Fortune takeoff inputs

The separate W53 panel in `build/roster-takeoff-w53/robofortune` contains 56 inputs and 6,080 original ticks against Robo-Fortune and Filia, covering both player slots and physical directions. All 48 aerial normal inputs differ at tick 8: after four idle ticks and four held Up ticks, the original selects the new aerial normal while W53 remains in JumpRise_N. The original first LP frame is move 129, zero-based record 1, pose 277, with one tick remaining, height 29 and vertical velocity 27.33333396911621. The other five normals enter their own authored records on that same tick. All 48 original first-frame expectations were checked directly.

Eight backward-walk-to-crouch controls agree through their full timelines without reaching the requested visible Crouch destination. Those original `unreached` grades remain notes. All original streams reach their final input, and ordinary and restored W53 playback agree.

`tick_robofortune` now reuses its ordered command scan and meter-gated entry through `animate_with_takeoff`. The Normals dispatcher's rising latch and trailing-threat publication run inside that command scan, so j.HK reads its authored latch on the immediate takeoff handoff. The existing unsigned-return super-meter rescan remains the animation callback. Head deployment, beam tier selection, reserve markers, Circuit Breaker and subsequent integration keep their existing paths.

Twelve focused checks exercise all six normals in both facings. They check the original first move, pose, zero-based record, remaining ticks and motion, then compare 32 updates after restoring immediately before the input, including meter and head state.

```powershell
build/roster-current-release/robofortune-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build build/roster-w55 --cases build/roster-takeoff-w53/robofortune/inputs.jsonl --out build/robofortune-agent/takeoff-w55
```

Use the rebuilt trace with the unchanged pinned exporter. Input SHA-256 is `ddf740fefa31f7a97fd193fec7157ea1f8bb9d1ef2fe07d23bdef551baba99d4`; original bank `7a53e99b9cb6d520dafec006a3a13794fb5b8926894db6762ff0e36703253638` remains reusable in `build/.roster-reference`. Rebuilt verification is required before counting the correction as matched.

This panel does not complete Robo-Fortune's wider first pass. Additional Headrone interactions, spending combinations, live combo-earned burst and OTG, full team interruption and presentation require separate evidence. The existing 1,096-input combat survey retains its recorded scope.

The separate [Headrone team resource panel](robofortune-team-heads.md) now earns heads through real c.HK inputs and measures tag-out, return and Ram spending. Its private candidate matches all 24 resource round trips over 48,592 ticks with restored execution. The strict object/contact timing comparisons retain 16 differences, and full character acceptance remains open.
