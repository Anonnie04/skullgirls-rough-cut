# Marie takeoff and crouch drag

The separate W53 panel at `build/roster-takeoff-w53/marie` contains 56 inputs and 6,080 original ticks. It covers the mirror and Filia, both player slots and both physical directions, with ordinary and restored host playback. All 56 inputs differ on W53; none has a rollback discrepancy. These inputs are separate from the frozen 1,120-case combat survey.

Forty-eight differences begin on tick 8. The original accepts the fresh aerial normal during the takeoff handoff while W53 remains in JumpRise_N 72. Marie now uses the existing `animate_with_takeoff` helper with her unchanged command, entry, meter-rescan callback and stage-floor argument. Her installed records continue to supply the animation, summons and impulses.

The native first frames in physical LP, MP, HP, LK, MK and HK order are moves 128, 130, 132, 129, 131 and 133. Their poses are 302, 319, 339, 313, 328 and 350, with remaining ticks 1, 3, 3, 1, 4 and 2. The original reports record 1 except MK, which reports record 2. The C++ playback cursor points to the following record, so focused tests compare `int(record)-1`. All six normals enter at height 30 and vertical speed 28.5.

The other eight differences begin when backward walking enters Crouching 23 on tick 51. The original retains local horizontal speed -1 for that observation, then reaches zero on the next tick. The driver now allows this authored drag update to consume the incoming walking speed. The requested visible Crouch destination was not reached by the original in these controls; retain that outcome as a note when frame agreement is restored.

The focused `--takeoff` mode checks all six normals in both directions, 32 subsequent updates after restoring the preceding fighter state, and both crouch-drag boundaries. It compares playback state, motion and team-meter state. The pinned original input hash is `1c8599484191e42bc99db539ce196b430bfc920b4a6c646b86f9cbea37ae76bc`; the reference bank is `3dccc62281db55de0cb9add2674cbff7c96ab3c2cbcfb2173a44f58723c2ae66`.

The source changes still require a common rebuilt executable and original-bank replay. No integrated pass is claimed here:

```powershell
build/roster-current-release/marie-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build <final-snapshot> --cases build/roster-takeoff-w53/marie/inputs.jsonl --out build/marie-agent/takeoff-final
```

Keep the unchanged original exporter when replaying the pinned reference bank. Full Mortuary Charge presentation, bunny relaunch and reflection, summon interruption, armor, additional team/DHC behavior and unmeasured transitions remain outside this panel. This correction does not sign off Marie's wider first pass.
