# Eliza takeoff input

The separate original comparison at `build/roster-takeoff-w53/eliza` covers 56 inputs and 6,080 ticks in mirror and Filia matchups, both player slots and both physical directions. Its 48 aerial-normal inputs expose the same first difference at tick 8: the original enters the requested attack during the immediate takeoff scan, while W53 remains in the jump rise and loses the fresh button. The eight walking-to-crouch controls agree completely without reaching their requested destination. They retain their original action-miss grades. All restored W53 replays agree with ordinary playback.

The original reference bank is `0684beef79d415eb777168e3fc567f84c3abcd21c44049d1605c1cd6b70300b3`; the frozen input hash is `078f4d429f637b35716025a87fce11f00b6a7ebf29d47557bda02f6356283809`.

Eliza now uses the existing `finish_takeoff` handoff after her ordinary animation update. The animation callback retains its capture-damage callback, meter rescan, Sekhmet reserve-return condition and surrounding world-motion integration. It therefore executes the authored aerial attack before motion is integrated without replacing her resource or capture handling.

`eliza-moves-test --takeoff` adds 12 focused checks, covering all six aerial normals in both directions and 32 updates after restoring the pre-takeoff state. The checks use the original move, pose, remaining record ticks and velocity. Original record 1 corresponds to the C++ playback's next-record cursor 2. Jumping heavy punch changes the entry impulse to Y = 21.333335876464844 and vertical speed = 19.83333396911621; the other five normals enter at Y = 32 and speed = 30.5. Restored movement and script variables, team variables and bits must remain identical.

W55's complete native replay agrees on all 56 inputs: 48 confirmed aerial actions and eight equal action misses over 6,080 ticks, with no rollback differences. Its separate focused C++ mode initially failed because that mode bypassed ordinary stage setup and left the floor at zero. The original fixture uses floor 64. The height calculation `(floor + 21.33333396911621) - floor` yields 21.33333396911621 at zero and 21.333335876464844 at 64 in binary32. The focused fixture now declares floor 64 and restores the caller's floor after the checks. The native expected height and the runtime calculation are unchanged.

Rebuild the focused test after the fixture correction. The original-bank replay command also reproduces the separate native comparison on a chosen immutable snapshot:

```powershell
build/roster-current-release/eliza-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build <final-snapshot> --cases build/roster-takeoff-w53/eliza/inputs.jsonl --out build/eliza-agent/takeoff-final
```

The original exporter in the final snapshot should retain the pinned reference identity. A successful comparison has 48 confirmed aerial actions, eight complete matching action misses and no rollback differences. This panel does not establish all blood-generation routes, the complete Sekhmet and Vampire modes, reserve interruptions or every team transition. Those wider requirements remain separate from the existing 1,112-case combat survey.
