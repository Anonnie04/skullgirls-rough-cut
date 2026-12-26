# Annie takeoff and throw meter

The additional W53 panel in `build/roster-takeoff-w53/annie` contains 56 inputs and 6,080 original ticks, covering mirrors and Filia, both player slots and both directions. Forty-eight first-airborne normal inputs differ at tick 8: the original selects the aerial normal while W53 remains in JumpRise_N. Eight walk-to-crouch inputs have fully identical observations without reaching the requested visible Crouch state. Their original outcome grades remain notes. No restored execution differs from its forward host run.

Annie's point driver now uses the existing `animate_with_takeoff` handoff and its existing command, entry and meter-rescan callbacks. The installed normal scripts still supply every entry offset and impulse. On the original first active tick, LP, MP, HP and LK have height 32 and velocity 30.5; MK and HK enter with height 24 and velocity 22.5. The twelve focused regressions cover all six normals in both directions, the original record, pose, remaining ticks, and continuation after restoring the preceding fighter state.

The separate W54 zero-meter capture panel in `build/roster-first54/resources/captures/annie.json` has eight matching aerial throws and sixteen different ground throws. In the first ground award, the original credits both teams with five meter and W54 credits only the victim. Forward grabs award on tick 51; back grabs award on tick 49, in both assignments and directions. All original streams reach their ending. These 24 inputs overlap the frozen combat survey and are not additional combat-survey cases.

The installed `s.Throw` move 158, record 8, independently adds five through owner-team destination `19:42` and opponent destination `11:42`. The shared grab host already publishes `19:42` for Beatdown and Parasoul but omitted Annie. Annie now uses that same publication gate before `set_meter` commits the live owner. This retains the authored expressions and amounts. Eight mirror regressions submit actual forward/back throw inputs from zero meter in both slots and directions, check both balances on every tick, and restore before the award to verify the entire continuation.

The original capture bank is preserved under `build/roster-first54/resources/captures/.reference/8ba85ef6a4d308217ea1320fe8467938a4edc739e7c09c090387c3a9d1ea9650`. No integrated pass is claimed until the final common source build is replayed. Use a new report folder and the unchanged original extractor when retaining the pinned cache:

```powershell
python -B scripts/roster_native.py --fast --jobs 1 --character annie --cases build/roster-takeoff-original/inputs.jsonl --build <final-snapshot> --out build/roster-takeoff-current
python -B scripts/roster_capture_meter.py --build <final-snapshot> --character annie --points build/roster-full52 --cache build/roster-first54/resources/captures/.reference --out build/annie-agent/captures-current
build/roster-current-release/annie-moves-test.exe runtime/data02 --takeoff
build/roster-current-release/annie-moves-test.exe runtime/data02 --throw-meter
```

These corrections do not sign off Annie's wider first pass. Dedicated Star Power presentation, additional team/DHC callbacks, live combo-earned recovery opportunities and unmeasured transitions remain separate work. The existing 1,312-case combat survey and earlier team reports retain their recorded scope.
